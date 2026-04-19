import numpy as np
import pandas as pd
from hmmlearn import hmm
from typing import Tuple, List, Dict, Optional
from loguru import logger
from ..core.config import settings
from .mock_data import generate_mock_ohlcv


class HMMRegimeDetector:
    """
    Hidden Markov Model for Market Regime Detection
    Identifies Bullish, Bearish, and Sideways market regimes
    """

    def __init__(self, n_regimes: int = 3):
        self.n_regimes = n_regimes
        self.model = hmm.GaussianHMM(
            n_components=n_regimes,
            covariance_type="full",
            n_iter=100,
            random_state=42
        )
        self.fitted = False
        self.regime_mapping = None

    def prepare_data(self, df: pd.DataFrame) -> np.ndarray:
        """Prepare features for HMM from OHLCV data"""
        # Calculate daily returns
        returns = np.log(df['close'] / df['close'].shift(1)).dropna()

        # Calculate volatility (rolling std of returns)
        volatility = returns.rolling(window=14).std().dropna()

        # Align returns and volatility
        aligned_returns = returns.iloc[-len(volatility):]

        # Combine features
        X = np.column_stack([aligned_returns, volatility])
        return X

    def fit(self, df: pd.DataFrame) -> None:
        """Fit the HMM model on historical data"""
        X = self.prepare_data(df)

        if len(X) < 50:
            logger.warning("Not enough data for fitting HMM")
            return

        self.model.fit(X)
        self.fitted = True
        self._map_regimes(X)
        logger.info(f"HMM model fitted with {self.n_regimes} regimes")

    def _map_regimes(self, X: np.ndarray) -> None:
        """Map HMM components to intuitive market regimes"""
        # Get mean returns for each component
        means = [self.model.means_[i][0] for i in range(self.n_regimes)]

        # Sort components by mean return
        sorted_indices = np.argsort(means)

        # Map: lowest = Bearish, middle = Sideways, highest = Bullish
        self.regime_mapping = {}
        if self.n_regimes == 3:
            self.regime_mapping[sorted_indices[0]] = "bearish"
            self.regime_mapping[sorted_indices[1]] = "sideways"
            self.regime_mapping[sorted_indices[2]] = "bullish"
        elif self.n_regimes == 2:
            self.regime_mapping[sorted_indices[0]] = "bearish"
            self.regime_mapping[sorted_indices[1]] = "bullish"

        logger.debug(f"Regime mapping: {self.regime_mapping}")

    def predict(self, df: pd.DataFrame) -> Tuple[str, Dict[str, float], np.ndarray]:
        """Predict current market regime"""
        if not self.fitted:
            self.fit(df)

        X = self.prepare_data(df)
        current_component = self.model.predict(X)[-1]

        # Get probabilities for each regime
        # Forward algorithm gives probabilities
        log_state_probs = self.model.score_samples(X)[1][-1]
        state_probs = np.exp(log_state_probs)

        # Convert to named regime probabilities
        regime_probs = {}
        if self.regime_mapping:
            for comp_idx, regime in self.regime_mapping.items():
                regime_probs[regime] = float(state_probs[comp_idx])

        predicted_regime = self.regime_mapping.get(current_component, "sideways") if self.regime_mapping else "sideways"

        return predicted_regime, regime_probs, X

    def get_regime_history(self, df: pd.DataFrame) -> List[str]:
        """Get predicted regimes for entire history"""
        if not self.fitted:
            self.fit(df)

        X = self.prepare_data(df)
        predictions = self.model.predict(X)

        if self.regime_mapping:
            return [self.regime_mapping.get(p, "sideways") for p in predictions]
        return [str(p) for p in predictions]


class MockHMMRegimeDetector(HMMRegimeDetector):
    """Mock version for testing without real data"""

    def __init__(self, n_regimes: int = 3):
        super().__init__(n_regimes)
        self.fitted = True
        self.regime_mapping = {0: "bearish", 1: "sideways", 2: "bullish"}

    def predict(self, df: pd.DataFrame) -> Tuple[str, Dict[str, float], np.ndarray]:
        """Return mock prediction that cycles through regimes"""
        import time
        seed = int(time.time() // 3600) % 3
        regimes = ["bullish", "sideways", "bearish"]
        current = regimes[seed]

        if current == "bullish":
            probs = {"bullish": 0.75, "sideways": 0.20, "bearish": 0.05}
        elif current == "bearish":
            probs = {"bullish": 0.05, "sideways": 0.15, "bearish": 0.80}
        else:
            probs = {"bullish": 0.15, "sideways": 0.70, "bearish": 0.15}

        X = np.zeros((1, 2))
        return current, probs, X


def get_regime_detector() -> HMMRegimeDetector:
    """Factory for regime detector based on mock mode"""
    from ..core.config import settings
    if settings.mock_mode:
        return MockHMMRegimeDetector(n_regimes=settings.hmm_n_regimes)
    return HMMRegimeDetector(n_regimes=settings.hmm_n_regimes)
