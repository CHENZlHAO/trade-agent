from pydantic_settings import BaseSettings
from typing import List
import logging
from loguru import logger


class Settings(BaseSettings):
    # Core Mode
    mock_mode: bool = True
    log_level: str = "INFO"

    # Binance API
    binance_api_key: str = ""
    binance_api_secret: str = ""
    binance_ed25519_private_key_path: str = "./config/binance_private_key.pem"

    # LunarCrush
    lunarcrush_api_key: str = ""

    # Telegram
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    # Hermes Agent
    hermes_model: str = "anthropic/claude-opus-4.6"
    hermes_max_iterations: int = 50
    hermes_save_trajectories: bool = True
    hermes_quiet_mode: bool = True

    # Database
    sqlite_db_path: str = "./data/trade_log.db"
    mongodb_url: str = "mongodb://admin:binancehermes123@mongodb:27017"
    mongodb_db_name: str = "binance_hermes"

    # Server
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Trading Configuration
    default_symbol: str = "BTC/USDT"
    initial_balance: float = 10000.0
    max_daily_loss: float = 0.05  # 5% max daily loss
    leverage: int = 1

    # Strategy Parameters
    # HMM Regime Detection
    hmm_n_regimes: int = 3
    # RSI Strategy
    rsi_period: int = 5
    rsi_overbought: float = 70.0
    rsi_oversold: float = 30.0
    # ADX Filter
    adx_period: int = 14
    adx_threshold: float = 25.0
    # ATR Stop-loss
    atr_period: int = 14
    atr_multiplier: float = 2.0
    # Social Sentiment
    social_volume_threshold: float = 2.0  # 2x above average

    model_config = {
        "env_file": ".env",
        "extra": "ignore"
    }


settings = Settings()
