from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum


class MarketRegime(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    SIDEWAYS = "sideways"


class TradingSignal(str, Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"
    CLOSE = "close"


class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"


class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"


class Position(BaseModel):
    symbol: str
    side: OrderSide
    entry_price: float
    amount: float
    timestamp: int
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    pnl: float = 0.0
    pnl_percent: float = 0.0


class TradeRecord(BaseModel):
    id: Optional[str] = None
    symbol: str
    side: OrderSide
    order_type: OrderType
    price: float
    amount: float
    cost: float
    fee: float
    timestamp: int
    regime: MarketRegime
    strategy: str
    signal_confidence: float
    pnl: Optional[float] = None
    pnl_percent: Optional[float] = None
    exit_price: Optional[float] = None
    exit_timestamp: Optional[int] = None
    is_mock: bool = False


class MarketAnalysis(BaseModel):
    symbol: str
    current_price: float
    regime: MarketRegime
    regime_probability: Dict[MarketRegime, float]
    rsi: float
    adx: float
    atr: float
    social_sentiment: Optional[float] = None
    galaxy_score: Optional[int] = None
    trading_signal: TradingSignal
    suggested_position_size: float
    stop_loss_price: Optional[float] = None
    timestamp: int


class PerformanceSummary(BaseModel):
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    total_pnl: float
    total_pnl_percent: float
    sharpe_ratio: float
    max_drawdown: float
    roi: float
    by_regime: Dict[MarketRegime, Dict[str, float]]


class DataExportRequest(BaseModel):
    start_date: Optional[int] = None
    end_date: Optional[int] = None
    symbols: Optional[List[str]] = None
    include_mock: bool = True
