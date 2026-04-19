import pandas as pd
import numpy as np
import ta
from typing import Dict, Optional


class TechnicalIndicators:
    """Calculate technical indicators for trading strategies"""

    @staticmethod
    def calculate_all(df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all required technical indicators"""
        df = df.copy()

        # RSI
        df['rsi'] = ta.momentum.rsi(df['close'], window=14)

        # ADX
        adx = ta.trend.adx(df['high'], df['low'], df['close'], window=14)
        df['adx'] = adx

        # ATR
        df['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'], window=14)

        # Bollinger Bands
        bollinger = ta.volatility.BollingerBands(df['close'], window=20, window_dev=2)
        df['bb_hband'] = bollinger.bollinger_hband()
        df['bb_mband'] = bollinger.bollinger_mavg()
        df['bb_lband'] = bollinger.bollinger_lband()
        df['bb_width'] = (df['bb_hband'] - df['bb_lband']) / df['bb_mband']

        # Moving Averages
        df['sma_20'] = ta.trend.sma_indicator(df['close'], window=20)
        df['sma_50'] = ta.trend.sma_indicator(df['close'], window=50)
        df['sma_200'] = ta.trend.sma_indicator(df['close'], window=200)

        # MACD
        macd = ta.trend.macd(df['close'])
        df['macd'] = macd
        df['macd_signal'] = ta.trend.macd_signal(df['close'])
        df['macd_diff'] = ta.trend.macd_diff(df['close'])

        # Volume indicators
        df['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])

        return df

    @staticmethod
    def get_current_values(df: pd.DataFrame) -> Dict[str, float]:
        """Get the latest values of all indicators"""
        df = TechnicalIndicators.calculate_all(df)
        last = df.iloc[-1]

        return {
            'rsi': float(last['rsi']) if pd.notna(last['rsi']) else 0,
            'adx': float(last['adx']) if pd.notna(last['adx']) else 0,
            'atr': float(last['atr']) if pd.notna(last['atr']) else 0,
            'bb_hband': float(last['bb_hband']) if pd.notna(last['bb_hband']) else 0,
            'bb_lband': float(last['bb_lband']) if pd.notna(last['bb_lband']) else 0,
            'bb_mband': float(last['bb_mband']) if pd.notna(last['bb_mband']) else 0,
            'sma_20': float(last['sma_20']) if pd.notna(last['sma_20']) else 0,
            'sma_50': float(last['sma_50']) if pd.notna(last['sma_50']) else 0,
            'macd': float(last['macd']) if pd.notna(last['macd']) else 0,
            'atr_pct': float(last['atr'] / last['close'] * 100) if last['close'] > 0 else 0
        }
