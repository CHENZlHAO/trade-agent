from ..core.config import settings

# Import factory functions
from .hmm_detector import get_regime_detector, HMMRegimeDetector
from .strategy import get_adaptive_strategy, AdaptiveStrategy
from .strategy_optimizer import get_strategy_optimizer, StrategyOptimizer
from .social_sentiment import get_lunarcrush_client, LunarCrushClient
from .database import get_trade_database, TradeDatabase
from .notifications import get_notification_service, NotificationService
from .binance_api import get_binance_client, BinanceAPIClient

# Create service instances (lazily initialized)
_binance_client = None
_regime_detector = None
_strategy = None
_strategy_optimizer = None
_lunarcrush_client = None
_trade_database = None
_notification_service = None


def binance_client():
    global _binance_client
    if _binance_client is None:
        _binance_client = get_binance_client()
    return _binance_client


def regime_detector():
    global _regime_detector
    if _regime_detector is None:
        _regime_detector = get_regime_detector()
    return _regime_detector


def adaptive_strategy():
    global _strategy
    if _strategy is None:
        _strategy = get_adaptive_strategy()
    return _strategy


def strategy_optimizer():
    global _strategy_optimizer
    if _strategy_optimizer is None:
        _strategy_optimizer = get_strategy_optimizer()
    return _strategy_optimizer


def lunarcrush_client():
    global _lunarcrush_client
    if _lunarcrush_client is None:
        _lunarcrush_client = get_lunarcrush_client()
    return _lunarcrush_client


def trade_database():
    global _trade_database
    if _trade_database is None:
        _trade_database = get_trade_database()
    return _trade_database


def notification_service():
    global _notification_service
    if _notification_service is None:
        _notification_service = get_notification_service()
    return _notification_service
