import ccxt
import json
import time
import base64
import hashlib
import hmac
from typing import Dict, List, Optional, Tuple
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
from loguru import logger
from ..core.config import settings


class BinanceAPIClient:
    """
    Binance API Client with Ed25519 signature support
    Supports REST API and WebSocket connection management
    """

    def __init__(self):
        self.api_key = settings.binance_api_key
        self.api_secret = settings.binance_api_secret
        self.private_key_path = settings.binance_ed25519_private_key_path

        # Initialize CCXT exchange - Testnet mode
        self.exchange = ccxt.binance({
            'apiKey': self.api_key,
            'secret': self.api_secret,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'spot',
            },
            'sandbox': True,
        })

        # For Ed25519 signed requests
        self.private_key = None
        self._load_ed25519_key()

        self.last_connection_check = 0
        logger.info("BinanceAPIClient initialized")

    def _load_ed25519_key(self) -> None:
        """Load Ed25519 private key from PEM file"""
        try:
            with open(self.private_key_path, 'rb') as f:
                pem_data = f.read()

            self.private_key = serialization.load_pem_private_key(
                pem_data,
                password=None,
                backend=default_backend()
            )

            if not isinstance(self.private_key, ed25519.Ed25519PrivateKey):
                raise ValueError("Not an Ed25519 private key")

            logger.info("Ed25519 private key loaded successfully")
        except FileNotFoundError:
            logger.warning(f"Ed25519 private key not found at {self.private_key_path}, falling back to HMAC")
        except Exception as e:
            logger.error(f"Failed to load Ed25519 key: {e}")

    def sign_ed25519(self, payload: str) -> str:
        """Sign payload with Ed25519 private key"""
        if self.private_key is None:
            raise ValueError("No Ed25519 private key loaded")

        signature = self.private_key.sign(payload.encode('utf-8'))
        return base64.b64encode(signature).decode('utf-8')

    def fetch_ohlcv(self, symbol: str = "BTC/USDT", timeframe: str = "1h", limit: int = 100) -> list:
        """Fetch OHLCV candlestick data"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            logger.debug(f"Fetched {len(ohlcv)} candles for {symbol}")
            return ohlcv
        except Exception as e:
            logger.error(f"Failed to fetch OHLCV: {e}")
            raise

    def fetch_ticker(self, symbol: str = "BTC/USDT") -> Dict:
        """Fetch current ticker"""
        try:
            return self.exchange.fetch_ticker(symbol)
        except Exception as e:
            logger.error(f"Failed to fetch ticker: {e}")
            raise

    def get_balance(self) -> Dict:
        """Fetch account balance"""
        try:
            return self.exchange.fetch_balance()
        except Exception as e:
            logger.error(f"Failed to fetch balance: {e}")
            raise

    def create_market_buy(self, symbol: str, amount: float) -> Dict:
        """Place market buy order"""
        try:
            order = self.exchange.create_market_buy_order(symbol, amount)
            logger.info(f"Market buy order created: {order['id']}, amount: {amount}")
            return order
        except Exception as e:
            logger.error(f"Failed to create market buy: {e}")
            raise

    def create_market_sell(self, symbol: str, amount: float) -> Dict:
        """Place market sell order"""
        try:
            order = self.exchange.create_market_sell_order(symbol, amount)
            logger.info(f"Market sell order created: {order['id']}, amount: {amount}")
            return order
        except Exception as e:
            logger.error(f"Failed to create market sell: {e}")
            raise

    def cancel_order(self, order_id: str, symbol: str) -> Dict:
        """Cancel existing order"""
        try:
            return self.exchange.cancel_order(order_id, symbol)
        except Exception as e:
            logger.error(f"Failed to cancel order: {e}")
            raise

    def check_connection(self) -> bool:
        """Check if API connection is working"""
        try:
            self.fetch_ticker("BTC/USDT")
            self.last_connection_check = time.time()
            return True
        except Exception:
            return False


class MockBinanceAPIClient(BinanceAPIClient):
    """Mock Binance API client for testing without real connections"""

    def __init__(self):
        self.api_key = "mock_key"
        self.api_secret = "mock_secret"
        self.private_key = None
        self.last_connection_check = time.time()
        self.mock_balance = {
            'USDT': {'free': 10000.0, 'used': 0.0, 'total': 10000.0},
            'BTC': {'free': 0.0, 'used': 0.0, 'total': 0.0},
        }
        self.mock_orders = []
        logger.info("MockBinanceAPIClient initialized")

    def fetch_ohlcv(self, symbol: str = "BTC/USDT", timeframe: str = "1h", limit: int = 100) -> list:
        """Generate realistic mock OHLCV data"""
        import random
        base_price = 68000
        result = []
        current_time = int(time.time() * 1000) - (limit * 3600 * 1000)

        for i in range(limit):
            volatility = 300
            open_p = base_price + random.gauss(0, volatility)
            high_p = open_p + abs(random.gauss(0, volatility))
            low_p = open_p - abs(random.gauss(0, volatility))
            close_p = (open_p + high_p + low_p) / 3 + random.gauss(0, volatility / 2)
            volume = random.uniform(10, 100)

            result.append([current_time, open_p, high_p, low_p, close_p, volume])
            current_time += 3600 * 1000
            base_price = close_p

        return result

    def fetch_ticker(self, symbol: str = "BTC/USDT") -> Dict:
        """Generate mock ticker"""
        import random
        base = 68000 + random.gauss(0, 500)
        return {
            'symbol': symbol,
            'last': base,
            'bid': base - 5,
            'ask': base + 5,
            'bidVolume': 1.2,
            'askVolume': 0.8,
            'timestamp': int(time.time() * 1000),
        }

    def get_balance(self) -> Dict:
        """Return mock balance"""
        return {'info': {}, 'free': {}, 'used': {}, 'total': {}, **self.mock_balance}

    def create_market_buy(self, symbol: str, amount: float) -> Dict:
        """Simulate market buy"""
        ticker = self.fetch_ticker(symbol)
        price = ticker['last']
        total_cost = price * amount

        # Update mock balance
        self.mock_balance['USDT']['free'] -= total_cost
        self.mock_balance['USDT']['used'] += 0
        self.mock_balance['BTC']['free'] += amount
        self.mock_balance['BTC']['used'] += 0

        order_id = f"mock_{int(time.time() * 1000)}"
        order = {
            'id': order_id,
            'symbol': symbol,
            'side': 'buy',
            'type': 'market',
            'price': price,
            'amount': amount,
            'cost': total_cost,
            'timestamp': int(time.time() * 1000),
            'status': 'closed',
        }
        self.mock_orders.append(order)
        logger.info(f"[MOCK] Created market buy: {amount} {symbol} at {price}")
        return order

    def create_market_sell(self, symbol: str, amount: float) -> Dict:
        """Simulate market sell"""
        ticker = self.fetch_ticker(symbol)
        price = ticker['last']
        total_revenue = price * amount

        # Update mock balance
        self.mock_balance['BTC']['free'] -= amount
        self.mock_balance['USDT']['free'] += total_revenue

        order_id = f"mock_{int(time.time() * 1000)}"
        order = {
            'id': order_id,
            'symbol': symbol,
            'side': 'sell',
            'type': 'market',
            'price': price,
            'amount': amount,
            'cost': total_revenue,
            'timestamp': int(time.time() * 1000),
            'status': 'closed',
        }
        self.mock_orders.append(order)
        logger.info(f"[MOCK] Created market sell: {amount} {symbol} at {price}")
        return order

    def check_connection(self) -> bool:
        """Always connected in mock mode"""
        return True


def get_binance_client() -> BinanceAPIClient:
    """Factory for Binance client based on mock mode"""
    if settings.mock_mode:
        return MockBinanceAPIClient()
    return BinanceAPIClient()
