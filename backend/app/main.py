from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import sys

from ..core.config import settings
from .api.routes import router

# Configure logging
logger.remove()
logger.add(sys.stderr, level=settings.log_level.upper())

# Create FastAPI app
app = FastAPI(
    title="Binance Hermes Agent",
    description="AI-powered adaptive trading agent for Binance with autonomous strategy optimization",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)


@app.on_event("startup")
async def startup_event():
    logger.info("=" * 50)
    logger.info("Starting Binance Hermes Agent")
    logger.info(f"Mock Mode: {settings.mock_mode}")
    logger.info(f"Default Symbol: {settings.default_symbol}")
    logger.info(f"Initial Balance: ${settings.initial_balance:.2f}")
    logger.info("=" * 50)


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Binance Hermes Agent")
