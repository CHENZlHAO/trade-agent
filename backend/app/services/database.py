import sqlite3
import json
import time
import pandas as pd
from typing import List, Optional, Dict
from datetime import datetime
from loguru import logger
from ..models.schemas import TradeRecord, PerformanceSummary, MarketRegime
from ..core.config import settings


class TradeDatabase:
    """SQLite database for storing trade history and performance data"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.sqlite_db_path
        self._init_db()

    def _init_db(self) -> None:
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create trades table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id TEXT PRIMARY KEY,
                symbol TEXT NOT NULL,
                side TEXT NOT NULL,
                order_type TEXT NOT NULL,
                price REAL NOT NULL,
                amount REAL NOT NULL,
                cost REAL NOT NULL,
                fee REAL NOT NULL,
                timestamp INTEGER NOT NULL,
                regime TEXT NOT NULL,
                strategy TEXT NOT NULL,
                signal_confidence REAL,
                pnl REAL,
                pnl_percent REAL,
                exit_price REAL,
                exit_timestamp INTEGER,
                is_mock INTEGER DEFAULT 0
            )
        ''')

        # Create strategies table for tracking threshold adjustments
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS strategy_adjustments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parameter_name TEXT NOT NULL,
                old_value REAL NOT NULL,
                new_value REAL NOT NULL,
                reason TEXT,
                timestamp INTEGER NOT NULL
            )
        ''')

        # Create performance metrics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance_daily (
                date TEXT PRIMARY KEY,
                starting_balance REAL,
                ending_balance REAL,
                total_trades INTEGER,
                winning_trades INTEGER,
                pnl REAL,
                max_drawdown REAL
            )
        ''')

        conn.commit()
        conn.close()
        logger.debug(f"Database initialized at {self.db_path}")

    def add_trade(self, trade: TradeRecord) -> bool:
        """Add a new trade record"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT OR REPLACE INTO trades (
                    id, symbol, side, order_type, price, amount, cost, fee,
                    timestamp, regime, strategy, signal_confidence, pnl,
                    pnl_percent, exit_price, exit_timestamp, is_mock
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                trade.id or f"{trade.timestamp}_{int(time.time() * 1000) % 1000}",
                trade.symbol,
                trade.side.value,
                trade.order_type.value,
                trade.price,
                trade.amount,
                trade.cost,
                0.0,  # fee
                trade.timestamp,
                trade.regime.value,
                trade.strategy,
                trade.signal_confidence,
                trade.pnl,
                trade.pnl_percent,
                trade.exit_price,
                trade.exit_timestamp,
                1 if trade.is_mock else 0
            ))
            conn.commit()
            logger.info(f"Trade added to database: {trade.side} {trade.amount} {trade.symbol}")
            return True
        except Exception as e:
            logger.error(f"Failed to add trade: {e}")
            return False
        finally:
            conn.close()

    def get_all_trades(self, include_mock: bool = True) -> List[Dict]:
        """Get all trades from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        if include_mock:
            cursor.execute('SELECT * FROM trades ORDER BY timestamp DESC')
        else:
            cursor.execute('SELECT * FROM trades WHERE is_mock = 0 ORDER BY timestamp DESC')

        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        result = [dict(zip(columns, row)) for row in rows]

        conn.close()
        return result

    def get_trades_as_dataframe(self, include_mock: bool = True) -> pd.DataFrame:
        """Get trades as pandas DataFrame for analysis"""
        trades = self.get_all_trades(include_mock)
        return pd.DataFrame(trades)

    def calculate_performance(self, include_mock: bool = True) -> PerformanceSummary:
        """Calculate performance metrics from trade history"""
        df = self.get_trades_as_dataframe(include_mock)

        if len(df) == 0:
            return PerformanceSummary(
                total_trades=0,
                winning_trades=0,
                losing_trades=0,
                win_rate=0,
                total_pnl=0,
                total_pnl_percent=0,
                sharpe_ratio=0,
                max_drawdown=0,
                roi=0,
                by_regime={}
            )

        # Filter closed trades with pnl
        closed_trades = df[df['pnl'].notna()]

        if len(closed_trades) == 0:
            return PerformanceSummary(
                total_trades=len(df),
                winning_trades=0,
                losing_trades=0,
                win_rate=0,
                total_pnl=0,
                total_pnl_percent=0,
                sharpe_ratio=0,
                max_drawdown=0,
                roi=0,
                by_regime={}
            )

        total_trades = len(closed_trades)
        winning_trades = len(closed_trades[closed_trades['pnl'] > 0])
        losing_trades = total_trades - winning_trades
        win_rate = winning_trades / total_trades if total_trades > 0 else 0

        total_pnl = closed_trades['pnl'].sum()
        total_pnl_percent = closed_trades['pnl_percent'].sum()

        # Calculate Sharpe ratio (assuming daily trades, simple approximation)
        if total_trades > 1:
            returns = closed_trades['pnl_percent'] / 100
            mean_return = returns.mean()
            std_return = returns.std() if returns.std() > 0 else 1
            sharpe_ratio = mean_return / std_return * (252 ** 0.5)  # annualized
        else:
            sharpe_ratio = 0

        # Calculate max drawdown
        cumulative = (1 + returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = abs(drawdown.min()) if len(drawdown) > 0 else 0

        # Performance by regime
        by_regime = {}
        for regime in ['bullish', 'bearish', 'sideways']:
            regime_trades = closed_trades[closed_trades['regime'] == regime]
            if len(regime_trades) > 0:
                by_regime[regime] = {
                    'count': len(regime_trades),
                    'win_rate': len(regime_trades[regime_trades['pnl'] > 0]) / len(regime_trades),
                    'total_pnl': regime_trades['pnl'].sum(),
                    'avg_pnl': regime_trades['pnl'].mean()
                }

        # Calculate ROI
        initial_balance = settings.initial_balance
        roi = total_pnl / initial_balance * 100

        return PerformanceSummary(
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            win_rate=win_rate,
            total_pnl=total_pnl,
            total_pnl_percent=total_pnl_percent,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown * 100,  # as percentage
            roi=roi,
            by_regime=by_regime
        )

    def export_to_excel(self, output_path: str, include_mock: bool = True) -> str:
        """Export all trade data to Excel file"""
        df = self.get_trades_as_dataframe(include_mock)

        # Add datetime column for readability
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')

        performance = self.calculate_performance(include_mock)

        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Trades', index=False)

            # Add performance summary sheet
            perf_data = {
                'Metric': [
                    'Total Trades', 'Winning Trades', 'Losing Trades', 'Win Rate',
                    'Total PnL', 'Total PnL %', 'Sharpe Ratio', 'Max Drawdown %', 'ROI %'
                ],
                'Value': [
                    performance.total_trades,
                    performance.winning_trades,
                    performance.losing_trades,
                    f"{performance.win_rate * 100:.2f}%",
                    f"{performance.total_pnl:.2f}",
                    f"{performance.total_pnl_percent:.2f}%",
                    f"{performance.sharpe_ratio:.2f}",
                    f"{performance.max_drawdown:.2f}%",
                    f"{performance.roi:.2f}%"
                ]
            }
            pd.DataFrame(perf_data).to_excel(writer, sheet_name='Performance', index=False)

        logger.info(f"Data exported to {output_path}")
        return output_path


def get_trade_database() -> TradeDatabase:
    """Get trade database instance"""
    return TradeDatabase()
