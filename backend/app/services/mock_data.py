import random
import datetime
from typing import List
import pandas as pd


def generate_mock_ohlcv(
    periods: int = 100,
    base_price: float = 68000,
    volatility: float = 0.02
) -> pd.DataFrame:
    """Generate realistic mock OHLCV data for testing"""
    data = []
    current_price = base_price
    now = datetime.datetime.now()

    for i in range(periods):
        # Random walk
        change = random.gauss(0, volatility * current_price)
        open_p = current_price
        close_p = open_p + change
        high_p = max(open_p, close_p) + abs(random.gauss(0, volatility * current_price / 2))
        low_p = min(open_p, close_p) - abs(random.gauss(0, volatility * current_price / 2))
        volume = random.uniform(10, 100)

        timestamp = int((now - datetime.timedelta(hours=periods - i)).timestamp() * 1000)

        data.append({
            'timestamp': timestamp,
            'open': open_p,
            'high': high_p,
            'low': low_p,
            'close': close_p,
            'volume': volume
        })

        current_price = close_p

    return pd.DataFrame(data)


def generate_trendy_mock_ohlcv(trend: str = "bullish", periods: int = 100) -> pd.DataFrame:
    """Generate mock OHLCV with a specific trend"""
    base_price = 68000
    volatility = 0.015

    if trend == "bullish":
        drift = 0.002
    elif trend == "bearish":
        drift = -0.002
    else:
        drift = 0

    data = []
    current_price = base_price
    now = datetime.datetime.now()

    for i in range(periods):
        change = random.gauss(drift * base_price, volatility * current_price)
        open_p = current_price
        close_p = open_p + change
        high_p = max(open_p, close_p) + abs(random.gauss(0, volatility * current_price / 2))
        low_p = min(open_p, close_p) - abs(random.gauss(0, volatility * current_price / 2))
        volume = random.uniform(10, 100) * (1 + abs(change) / 1000)

        timestamp = int((now - datetime.timedelta(hours=periods - i)).timestamp() * 1000)

        data.append({
            'timestamp': timestamp,
            'open': open_p,
            'high': high_p,
            'low': low_p,
            'close': close_p,
            'volume': volume
        })

        current_price = close_p

    return pd.DataFrame(data)
