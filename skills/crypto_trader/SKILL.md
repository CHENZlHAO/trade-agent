---
name: crypto-trader-binance
description: Adaptive AI-powered crypto trading agent for Binance with HMM regime detection and autonomous strategy optimization
author: Binance Hermes Agent
category: trading
---

# Crypto Trader: Binance Adaptive Trading Skill

## Overview

This skill implements an adaptive trading system that changes strategy based on detected market regimes using Hidden Markov Model (HMM). It integrates social sentiment from LunarCrush and provides autonomous parameter optimization.

## Trigger Conditions

- When user asks to analyze BTC/USDT market
- When requesting trading signal for any symbol
- When strategy optimization is requested
- When executing orders based on current analysis

## Step-by-Step Execution

### 1. Market Data Acquisition
1. Fetch latest 100 1-hour OHLCV candles from Binance
2. Verify connection is alive
3. If mock mode, generate realistic trending data

### 2. Market Regime Detection
1. Prepare features from OHLCV: (returns, volatility)
2. Run HMM prediction
3. Get probabilities for Bullish/Bearish/Sideways regimes
4. Select most probable regime

### 3. Technical Indicator Calculation
- Calculate RSI(5) for momentum
- Calculate ADX(14) for trend strength filtering
- Calculate ATR(14) for volatility and stop-loss
- Calculate Bollinger Bands for mean reversion

### 4. Strategy Selection & Signal Generation

**If Bullish Regime:**
- Only valid if ADX > 25 (strong trend confirmation)
- **BUY** signal when RSI > 70 (momentum chasing)
- **CLOSE** signal when RSI < 56 (cool off after momentum)
- Stop-loss = entry_price - 2 × ATR

**If Sideways Regime:**
- **BUY** signal when price ≤ lower Bollinger Band
- **SELL** signal when price ≥ upper Bollinger Band
- Stop-loss = entry_price - 2 × ATR

**If Bearish Regime:**
- **CLOSE** all positions
- Hold cash

### 5. Position Sizing
```
position_size = (0.01 × account_balance / ATR) × leverage / current_price
```
This is volatility-weighted position sizing - risk only 1% of account per ATR unit.

### 6. Order Execution
1. Verify signal confidence from regime probability
2. Send market order to Binance via WebSocket API (or REST)
3. Record trade to SQLite database with regime metadata
4. Send Telegram notification
5. Update performance metrics

### 7. Autonomous Optimization
1. Calculate performance by regime
2. Compare win rates against thresholds
3. Generate parameter adjustment suggestions:
   - Low win rate → increase RSI threshold (more selective)
   - High win rate → decrease RSI threshold (more trades)
   - Losing in sideways → increase ATR multiplier (wider stops)
4. Log all changes to database
5. Notify user of suggested changes

## Key Parameters (Stored in settings)

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `rsi_overbought` | 70.0 | RSI threshold for bullish entry |
| `adx_threshold` | 25.0 | Minimum ADX for trend confirmation |
| `atr_multiplier` | 2.0 | Stop-loss distance in ATR units |
| `social_volume_threshold` | 2.0 | Social volume multiple for breakout confirmation |

## Performance Tracking

- All trades logged to SQLite with regime metadata
- Performance calculated: win rate, total PnL, Sharpe, max drawdown
- Breakdown by regime for targeted optimization
- Export to CSV/Excel available

## Security Requirements

- Ed25519 private key never exposed in code
- All keys loaded from environment variables
- No withdrawals ever permitted in API settings
- Daily max loss hard stop at 5%

## Best Practices

1. Always check regime before acting - don't fight the trend
2. Let optimization work - don't override too frequently
3. Use small leverage (1-3x) even when strategy says otherwise
4. Monitor performance weekly
5. Export trade logs for offline analysis
6. Accept that in bear markets, sitting in cash is a strategy

## Error Handling

- If Binance API connection fails → retry with exponential backoff
- If HMM not fitted → fit on current data
- If insufficient balance → reduce position size
- If API rate limit hit → pause and retry after 60s

## Reference Projects

- [fincept-corporation/finceptterminal](https://github.com/fincept-corporation/finceptterminal) - Professional trading terminal UI inspiration
- [open-dev-society/openstock](https://github.com/open-dev-society/openstock) - Open source stock charting reference

## Hermes Integration

- Uses Hermes memory for storing strategy preferences
- Uses Hermes skills for incremental learning
- Saves successful adjustments as new skill patterns
- Enables continuous improvement through interaction
