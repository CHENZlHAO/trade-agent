import pandas as pd
import numpy as np
from typing import Tuple, Dict, Optional
from loguru import logger

from ..models.schemas import MarketRegime, TradingSignal
from ..core.config import settings
from .hmm_detector import HMMRegimeDetector, get_regime_detector
from .technical_indicators import TechnicalIndicators


class AdaptiveStrategy:
    """
    Adaptive Trading Strategy that changes based on detected market regime:
    - Bullish: RSI(5) > 70 momentum chasing
    - Sideways: Bollinger Bands mean reversion
    - Bearish: Hold cash / hedge
    """

    def __init__(self, regime_detector: HMMRegimeDetector = None):
        self.regime_detector = regime_detector or get_regime_detector()
        self.params = {
            'rsi_period': settings.rsi_period,
            'rsi_overbought': settings.rsi_overbought,
            'rsi_oversold': settings.rsi_oversold,
            'adx_threshold': settings.adx_threshold,
            'atr_multiplier': settings.atr_multiplier,
        }

    def analyze(self, df: pd.DataFrame) -> Tuple[MarketRegime, Dict[MarketRegime, float], TradingSignal, Dict, float]:
        """
        Perform full market analysis and generate trading signal
        Returns: (regime, regime_probabilities, signal, indicators, stop_loss_price)
        """
        # Detect market regime
        regime_str, regime_probs, _ = self.regime_detector.predict(df)
        regime = MarketRegime(regime_str)

        # Calculate technical indicators
        indicators = TechnicalIndicators.get_current_values(df)
        current_price = float(df['close'].iloc[-1])

        # Generate signal based on regime
        signal, confidence, stop_loss = self._generate_signal_by_regime(
            regime, indicators, current_price
        )

        # Calculate position size based on ATR volatility
        suggested_position_size = self._calculate_position_size(
            current_price, indicators['atr'], settings.initial_balance
        )

        analysis_result = {
            'regime': regime,
            'regime_probability': regime_probs,
            'current_price': current_price,
            'rsi': indicators['rsi'],
            'adx': indicators['adx'],
            'atr': indicators['atr'],
            'suggested_position_size': suggested_position_size,
            'stop_loss_price': stop_loss,
        }

        return regime, regime_probs, signal, analysis_result, stop_loss

    def _generate_signal_by_regime(
        self,
        regime: MarketRegime,
        indicators: Dict[str, float],
        current_price: float
    ) -> Tuple[TradingSignal, float, Optional[float]]:
        """Generate trading signal based on current market regime"""

        rsi = indicators['rsi']
        adx = indicators['adx']
        atr = indicators['atr']

        if regime == MarketRegime.BULLISH:
            return self._bullish_strategy(rsi, adx, atr, current_price)

        elif regime == MarketRegime.SIDEWAYS:
            return self._sideways_strategy(rsi, indicators, current_price, atr)

        elif regime == MarketRegime.BEARISH:
            return self._bearish_strategy()

        return TradingSignal.HOLD, 0.5, None

    def _bullish_strategy(
        self, rsi: float, adx: float, atr: float, current_price: float
    ) -> Tuple[TradingSignal, float, Optional[float]]:
        """
        Bullish strategy:
        - Only take signal if ADX > threshold (strong trend)
        - Buy when RSI > overbought (momentum chasing)
        - Stop loss based on ATR
        """
        stop_loss = current_price - self.params['atr_multiplier'] * atr

        if adx < self.params['adx_threshold']:
            logger.debug("ADX below threshold, holding even in bullish regime")
            return TradingSignal.HOLD, 0.3, stop_loss

        if rsi > self.params['rsi_overbought']:
            logger.info(f"Bullish momentum signal triggered: RSI={rsi:.1f}, ADX={adx:.1f}")
            return TradingSignal.BUY, 0.75, stop_loss

        elif rsi < self.params['rsi_overbought'] * 0.8:
            logger.info(f"Bullish regime but RSI cooled off - suggesting close")
            return TradingSignal.CLOSE, 0.6, stop_loss

        return TradingSignal.HOLD, 0.5, stop_loss

    def _sideways_strategy(
        self, rsi: float, indicators: Dict[str, float], current_price: float, atr: float
    ) -> Tuple[TradingSignal, float, Optional[float]]:
        """
        Sideways / Range-bound strategy:
        - Mean reversion using Bollinger Bands
        - Buy when price touches lower band
        - Sell when price touches upper band
        """
        upper = indicators['bb_hband']
        lower = indicators['bb_lband']

        stop_loss_buy = current_price - self.params['atr_multiplier'] * atr
        stop_loss_sell = current_price + self.params['atr_multiplier'] * atr

        if current_price <= lower:
            logger.info(f"Mean reversion buy signal: price near lower band {current_price:.2f} <= {lower:.2f}")
            return TradingSignal.BUY, 0.7, stop_loss_buy

        elif current_price >= upper:
            logger.info(f"Mean reversion sell signal: price near upper band {current_price:.2f} >= {upper:.2f}")
            return TradingSignal.SELL, 0.7, stop_loss_sell

        return TradingSignal.HOLD, 0.5, None

    def _bearish_strategy(self) -> Tuple[TradingSignal, float, None]:
        """
        Bearish strategy:
        - Close all positions and hold cash
        """
        logger.info("Bearish regime detected - suggesting cash position")
        return TradingSignal.CLOSE, 0.8, None

    def _calculate_position_size(
        self, current_price: float, atr: float, account_balance: float
    ) -> float:
        """
        Calculate position size based on ATR volatility (volatility scaling)
        Risk 1-2% of account balance per trade based on ATR
        """
        if atr == 0 or current_price == 0:
            return 0

        # Risk 1% of account per ATR unit
        risk_per_trade = account_balance * 0.01
        position_size = (risk_per_trade / atr) * settings.leverage

        # Calculate how many coins/units this represents
        units = position_size / current_price

        logger.debug(f"Position sizing: {units:.4f} units based on ATR={atr:.2f}")
        return float(units)


class MockAdaptiveStrategy(AdaptiveStrategy):
    """Mock strategy for demo mode"""

    def analyze(self, df: pd.DataFrame) -> Tuple[MarketRegime, Dict[MarketRegime, float], TradingSignal, Dict, float]:
        """Return realistic mock analysis"""
        import time
        current_time = int(time.time()) % 10

        if current_time < 4:
            regime = MarketRegime.BULLISH
            probs = {MarketRegime.BULLISH: 0.68, MarketRegime.SIDEWAYS: 0.22, MarketRegime.BEARISH: 0.10}
            signal = TradingSignal.BUY if current_time % 3 == 0 else TradingSignal.HOLD
            rsi = 72.3 if signal == TradingSignal.BUY else 61.5
            current_price = 68500 + (current_time * 100)
            adx = 28.5
            atr = 850
            stop_loss = current_price - 2 * atr
        elif current_time < 7:
            regime = MarketRegime.SIDEWAYS
            probs = {MarketRegime.BULLISH: 0.15, MarketRegime.SIDEWAYS: 0.70, MarketRegime.BEARISH: 0.15}
            signal = TradingSignal.HOLD
            rsi = 51.2
            current_price = 67200
            adx = 18.3
            atr = 420
            stop_loss = current_price - 2 * atr
        else:
            regime = MarketRegime.BEARISH
            probs = {MarketRegime.BULLISH: 0.08, MarketRegime.SIDEWAYS: 0.12, MarketRegime.BEARISH: 0.80}
            signal = TradingSignal.CLOSE
            rsi = 28.5
            current_price = 62800
            adx = 35.2
            atr = 1200
            stop_loss = current_price + 2 * atr

        suggested_position = 0.014 if signal == TradingSignal.BUY else 0

        analysis_result = {
            'regime': regime,
            'regime_probability': {k.value: v for k, v in probs.items()},
            'current_price': current_price,
            'rsi': rsi,
            'adx': adx,
            'atr': atr,
            'suggested_position_size': suggested_position,
            'stop_loss_price': stop_loss,
        }

        return regime, {k.value: v for k, v in probs.items()}, signal, analysis_result, stop_loss


def get_adaptive_strategy() -> AdaptiveStrategy:
    """Factory for strategy based on mock mode"""
    from ..core.config import settings
    if settings.mock_mode:
        return MockAdaptiveStrategy()
    return AdaptiveStrategy()
