from typing import Dict, Optional, List
from loguru import logger
from ..models.schemas import PerformanceSummary
from ..core.config import settings
from .database import TradeDatabase
from .notifications import NotificationService, get_notification_service


class StrategyOptimizer:
    """
    Autonomous Strategy Optimization
    Analyzes trade performance and suggests parameter adjustments
    based on performance by market regime
    """

    def __init__(
        self,
        db: TradeDatabase = None,
        notifications: NotificationService = None
    ):
        self.db = db or TradeDatabase()
        self.notifications = notifications or get_notification_service()
        self.current_params = {
            'rsi_overbought': settings.rsi_overbought,
            'rsi_oversold': settings.rsi_oversold,
            'adx_threshold': settings.adx_threshold,
            'atr_multiplier': settings.atr_multiplier,
            'social_volume_threshold': settings.social_volume_threshold,
        }
        logger.info("StrategyOptimizer initialized")

    def analyze_performance(self) -> PerformanceSummary:
        """Get current performance analysis"""
        return self.db.calculate_performance(include_mock=settings.mock_mode)

    def suggest_adjustments(self) -> List[Dict]:
        """Suggest parameter adjustments based on performance data"""
        performance = self.analyze_performance()
        suggestions = []

        # Check performance by regime
        by_regime = performance.by_regime

        # If bullish performance is poor, adjust RSI threshold
        if 'bullish' in by_regime:
            bull_perf = by_regime['bullish']
            if bull_perf['win_rate'] < 0.4 and bull_perf['count'] >= 5:
                # Poor performance in bullish - need to be more selective
                new_threshold = self.current_params['rsi_overbought'] + 2
                suggestions.append({
                    'parameter': 'rsi_overbought',
                    'old_value': self.current_params['rsi_overbought'],
                    'new_value': new_threshold,
                    'reason': f"Low win rate ({bull_perf['win_rate']:.1%}) in bullish regime. Increasing RSI threshold for more selective entry."
                })
            elif bull_perf['win_rate'] > 0.7 and bull_perf['count'] >= 5:
                # Good performance - lower threshold to take more trades
                new_threshold = self.current_params['rsi_overbought'] - 2
                suggestions.append({
                    'parameter': 'rsi_overbought',
                    'old_value': self.current_params['rsi_overbought'],
                    'new_value': new_threshold,
                    'reason': f"High win rate ({bull_perf['win_rate']:.1%}) in bullish regime. Decreasing RSI threshold to take more entries."
                })

        # If sideways performance is poor, adjust ATR multiplier
        if 'sideways' in by_regime:
            sideways_perf = by_regime['sideways']
            if sideways_perf['total_pnl'] < 0 and sideways_perf['count'] >= 5:
                # Losing money in sideways - widen stop loss
                new_multiplier = self.current_params['atr_multiplier'] + 0.5
                suggestions.append({
                    'parameter': 'atr_multiplier',
                    'old_value': self.current_params['atr_multiplier'],
                    'new_value': new_multiplier,
                    'reason': f"Negative PnL ({sideways_perf['total_pnl']:.2f}) in sideways regime. Increasing ATR multiplier to widen stop loss."
                })

        # If ADX is filtering too many good trades, lower the threshold
        if performance.win_rate > 0.6 and performance.total_trades < 3:
            new_threshold = self.current_params['adx_threshold'] - 3
            suggestions.append({
                'parameter': 'adx_threshold',
                'old_value': self.current_params['adx_threshold'],
                'new_value': new_threshold,
                'reason': f"Low number of trades ({performance.total_trades}) but high win rate ({performance.win_rate:.1%}). Lowering ADX threshold to take more signals."
            })

        logger.info(f"Generated {len(suggestions)} parameter adjustment suggestions")
        return suggestions

    def apply_suggestion(self, suggestion: Dict) -> None:
        """Apply a suggested parameter adjustment and notify"""
        param = suggestion['parameter']
        old_val = suggestion['old_value']
        new_val = suggestion['new_value']
        reason = suggestion['reason']

        self.current_params[param] = new_val

        # Log to database
        conn = self.db.conn
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO strategy_adjustments (parameter_name, old_value, new_value, reason, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (param, old_val, new_val, reason, int(time.time())))
        conn.commit()

        # Send notification
        self.notifications.send_strategy_adjustment(param, old_val, new_val, reason)
        logger.info(f"Applied parameter adjustment: {param} {old_val} -> {new_val}")

    def get_optimization_summary(self) -> Dict:
        """Get summary of current optimization status"""
        performance = self.analyze_performance()
        suggestions = self.suggest_adjustments()

        return {
            'current_performance': performance.dict(),
            'current_parameters': self.current_params,
            'pending_suggestions': suggestions,
            'pending_count': len(suggestions)
        }


class MockStrategyOptimizer(StrategyOptimizer):
    """Mock optimizer for demo mode"""

    def suggest_adjustments(self) -> List[Dict]:
        """Return mock suggestions for demo"""
        return [
            {
                'parameter': 'rsi_overbought',
                'old_value': 70.0,
                'new_value': 72.0,
                'reason': "Based on recent performance in sideways market, more selective entries improve win rate."
            }
        ]

    def get_optimization_summary(self) -> Dict:
        """Return mock optimization summary"""
        return {
            'current_performance': {
                'total_trades': 12,
                'winning_trades': 6,
                'losing_trades': 6,
                'win_rate': 0.5,
                'total_pnl': 128.50,
                'sharpe_ratio': 0.85,
                'max_drawdown': 3.2,
                'roi': 1.285
            },
            'current_parameters': self.current_params,
            'pending_suggestions': self.suggest_adjustments(),
            'pending_count': 1
        }


def get_strategy_optimizer() -> StrategyOptimizer:
    """Factory for strategy optimizer based on mock mode"""
    from ..core.config import settings
    if settings.mock_mode:
        return MockStrategyOptimizer()
    return StrategyOptimizer()
