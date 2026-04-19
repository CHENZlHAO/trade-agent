#!/usr/bin/env python3
"""
Binance Hermes Agent - AI-Powered Adaptive Trading Agent
Main entry point for standalone running
"""

import os
import sys
import asyncio
import click
from dotenv import load_dotenv

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

from app.core.config import settings
from app.services import (
    binance_client,
    adaptive_strategy,
    strategy_optimizer,
    trade_database,
    notification_service
)


@click.group()
def cli():
    """Binance Hermes Agent CLI"""
    load_dotenv()
    pass


@cli.command()
@click.option('--host', default='0.0.0.0', help='Host to bind')
@click.option('--port', default=8000, help='Port to listen')
@click.option('--reload/--no-reload', default=True, help='Enable auto-reload')
def serve(host, port, reload):
    """Start the FastAPI server"""
    import uvicorn
    click.echo(f"🚀 Starting Binance Hermes Agent on {host}:{port}")
    click.echo(f"📊 Mock Mode: {settings.mock_mode}")
    uvicorn.run("backend.app.main:app", host=host, port=port, reload=reload)


@cli.command()
def analyze:
    """Run single market analysis and print results"""
    from binance_client import binance_client
    from adaptive_strategy import adaptive_strategy
    import pandas as pd

    symbol = settings.default_symbol
    click.echo(f"🔍 Analyzing {symbol}...")

    # Fetch data
    ohlcv = binance_client().fetch_ohlcv(symbol, limit=100)
    df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])

    # Analyze
    regime, regime_probs, signal, analysis, stop_loss = adaptive_strategy().analyze(df)

    click.echo("\n📈 Analysis Results:")
    click.echo(f"  Current Price: ${analysis['current_price']:.2f}")
    click.echo(f"  Market Regime: {regime.upper()}")
    click.echo(f"  Regime Probabilities:")
    for r, p in regime_probs.items():
        click.echo(f"    {r}: {p*100:.1f}%")
    click.echo(f"  RSI: {analysis['rsi']:.1f}")
    click.echo(f"  ADX: {analysis['adx']:.1f}")
    click.echo(f"  ATR: {analysis['atr']:.2f}")
    click.echo(f"  Trading Signal: {signal.value.upper()}")
    click.echo(f"  Suggested Position Size: {analysis['suggested_position_size']:.4f} BTC")
    if stop_loss:
        click.echo(f"  Stop-Loss: ${stop_loss:.2f}")


@cli.command()
def performance:
    """Show performance summary"""
    perf = strategy_optimizer().analyze_performance()

    click.echo("\n📊 Performance Summary")
    click.echo("=" * 40)
    click.echo(f"Total Trades: {perf.total_trades}")
    click.echo(f"Winning Trades: {perf.winning_trades}")
    click.echo(f"Losing Trades: {perf.losing_trades}")
    click.echo(f"Win Rate: {perf.win_rate*100:.1f}%")
    click.echo(f"Total PnL: ${perf.total_pnl:.2f}")
    click.echo(f"ROI: {perf.roi:.2f}%")
    click.echo(f"Sharpe Ratio: {perf.sharpe_ratio:.2f}")
    click.echo(f"Max Drawdown: {perf.max_drawdown:.2f}%")


@cli.command()
def optimize:
    """Show optimization suggestions"""
    suggestions = strategy_optimizer().suggest_adjustments()

    if not suggestions:
        click.echo("✅ No optimization suggestions at this time.")
        return

    click.echo("\n💡 Optimization Suggestions")
    click.echo("=" * 40)
    for i, sug in enumerate(suggestions, 1):
        click.echo(f"\n{i}. {sug['parameter']}")
        click.echo(f"   Old: {sug['old_value']}")
        click.echo(f"   New: {sug['new_value']}")
        click.echo(f"   Reason: {sug['reason']}")


@cli.command()
def health:
    """Check connection health"""
    is_connected = binance_client().check_connection()
    if is_connected:
        click.echo("✅ Binance API connection OK")
        if settings.mock_mode:
            click.echo("ℹ️  Running in MOCK MODE - no real trades")
    else:
        click.echo("❌ Binance API connection failed")


if __name__ == "__main__":
    cli()
