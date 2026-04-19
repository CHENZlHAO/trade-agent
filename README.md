# Binance Hermes Agent 🤖

AI-powered adaptive trading agent for Binance, built on the Hermes framework with autonomous strategy optimization.

## Overview

This project implements an advanced trading agent that:

- **Detects Market Regimes** using Hidden Markov Model (HMM) - Bullish/Bearish/Sideways
- **Adapts Strategy** based on detected regime:
  - 🐂 **Bullish**: Momentum chasing with RSI(5) + ADX filter
  - ↔️ **Sideways**: Bollinger Bands mean reversion
  - 🐻 **Bearish**: Cash position / hedging
- **Autonomous Optimization**: Analyzes performance and suggests parameter adjustments
- **Social Sentiment**: Integrates LunarCrush Galaxy Score for narrative momentum
- **Security**: Uses Ed25519 signatures (recommended by Binance)
- **Visualization**: Full React dashboard with charts and performance tracking
- **Data Export**: Export trade history to CSV/Excel
- **Mock Mode**: Run and test without any API keys

## Architecture

```
Binance_Hermes_Agent/
├── backend/                 # Python FastAPI backend
│   └── app/
│       ├── api/            # API routes
│       ├── core/           # Configuration
│       ├── models/         # Pydantic schemas
│       ├── services/       # Business logic
│       │   ├── hmm_detector.py          # HMM market regime detection
│       │   ├── strategy.py              # Adaptive strategy engine
│       │   ├── strategy_optimizer.py    # Autonomous optimization
│       │   ├── social_sentiment.py      # LunarCrush integration
│       │   └── database.py              # Trade logging SQLite
│       └── tools/
│           └── binance_api.py   # Binance API with Ed25519
├── frontend/               # React + Tailwind CSS dashboard
│   └── src/
│       ├── components/    # React components
│       └── App.jsx        # Main application
├── config/                # Configuration files
├── data/                  # SQLite trade database (gitignored)
├── skills/                # Hermes skills directory
├── docker-compose.yml     # Docker composition
├── .env.example           # Environment template
└── README.md
```

## Features

| Feature | Description |
|---------|-------------|
| **MOCK_MODE** | Run in mock mode without real API keys for testing |
| **HMM Regime Detection** | Automatic detection of market states |
| **Adaptive Strategies** | Different strategies for different regimes |
| **Volatility Scaling** | Position sizing based on ATR |
| **Performance Tracking** | Full trade logging and performance metrics |
| **Autonomous Optimization** | Automatic parameter adjustment suggestions |
| **Social Sentiment** | LunarCrush Galaxy Score integration |
| **Ed25519 Signatures** | Fast and secure Binance API authentication |
| **Telegram Notifications** | Trade alerts and strategy updates |
| **Data Export** | CSV/Excel export of trade history |
| **Docker Ready** | One-click deployment with Docker Compose |
| **Responsive UI** | Modern React dashboard with real-time charts |

## Quick Start with Docker 🐳

### 1. Clone/Create Project

This project is already at `~/Desktop/Binance_Hermes_Agent/`

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` - if you just want to test, keep `MOCK_MODE=true` and you don't need any API keys!

**Required API Keys for live trading:**

| Key | Where to get | Required |
|-----|--------------|----------|
| `BINANCE_API_KEY` | Binance API Management | ✅ Live / ❌ Mock |
| `BINANCE_API_SECRET` | Binance API Management | ✅ Live / ❌ Mock |
| `BINANCE_ED25519_PRIVATE_KEY_PATH` | Generate yourself | Optional (recommended) |
| `LUNARCRUSH_API_KEY` | https://lunarcrush.com/developers | Optional |
| `TELEGRAM_BOT_TOKEN` | @BotFather on Telegram | Optional |
| `TELEGRAM_CHAT_ID` | @userinfobot on Telegram | Optional |

### 3. Generate Ed25519 Private Key (Optional but Recommended)

```bash
# Generate Ed25519 private key
openssl genpkey -algorithm Ed25519 -out config/binance_private_key.pem
# Extract public key to import into Binance
openssl pkey -in config/binance_private_key.pem -pubout
```

Copy the public key into your Binance API settings.

### 4. Start with Docker Compose

```bash
docker-compose up --build
```

Wait a minute for the build to complete, then open:
- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MOCK_MODE` | `true` | Run with mock data, no real API calls needed |
| `BINANCE_API_KEY` | - | Binance API key |
| `BINANCE_API_SECRET` | - | Binance API secret |
| `BINANCE_ED25519_PRIVATE_KEY_PATH` | `./config/binance_private_key.pem` | Path to Ed25519 private key |
| `LUNARCRUSH_API_KEY` | - | LunarCrush API key for social sentiment |
| `TELEGRAM_BOT_TOKEN` | - | Telegram bot token for notifications |
| `TELEGRAM_CHAT_ID` | - | Telegram chat ID for notifications |
| `DEFAULT_SYMBOL` | `BTC/USDT` | Default trading pair |
| `INITIAL_BALANCE` | `10000.0` | Initial account balance for performance tracking |
| `MAX_DAILY_LOSS` | `0.05` | 5% max daily loss (hard stop) |
| `RSI_PERIOD` | `5` | RSI period |
| `RSI_OVERBOUGHT` | `70.0` | RSI overbought threshold |
| `ADX_THRESHOLD` | `25.0` | ADX trend strength threshold |
| `ATR_MULTIPLIER` | `2.0` | ATR stop-loss multiplier |

## Strategy Explained

### Market Regime Detection (HMM)

The Hidden Markov Model continuously observes:
- Price returns
- Volatility (rolling standard deviation)

From these observations, it decodes the most likely hidden market regime:
- **Bullish**: Positive expected returns, trending up
- **Bearish**: Negative expected returns, trending down
- **Sideways**: Neutral returns, low volatility range-bound

### Strategy by Regime

**Bullish Regime:**
- Entry when `RSI(5) > 70 AND ADX > 25` (strong momentum confirmation)
- Exit when `RSI(5) < 70`
- Stop-loss: `Entry Price - 2 * ATR`

**Sideways Regime:**
- Buy when price touches lower Bollinger Band
- Sell when price touches upper Bollinger Band
- Uses mean reversion properties of range-bound markets

**Bearish Regime:**
- Close all long positions
- Hold cash
- (Optional: open hedge positions if you prefer)

### Position Sizing

Uses **ATR Volatility Scaling**:
- Risk 1% of account per ATR unit
- Higher volatility = smaller position size
- Lower volatility = larger position size

This naturally adapts to changing market conditions.

### Autonomous Optimization

The agent tracks performance by regime and automatically suggests parameter adjustments:

- If win rate in bullish is low → increase RSI threshold for more selectivity
- If win rate in bullish is high → decrease RSI threshold to take more trades
- If losing in sideways → widen stop-loss by increasing ATR multiplier
- If few trades but high win rate → lower ADX threshold to take more signals

## Data Export

From the frontend, click **Export CSV** to download your full trade history. You can also export via the API:

```
GET /api/export/trades/csv
POST /api/export/trades → Excel
```

## Security Best Practices

1. **Never enable withdrawals** on your API key
2. **Use IP whitelisting** in Binance API settings
3. **Store private keys securely** - never commit to git
4. **Use Ed25519** instead of HMAC/RSA for better security and performance
5. **Set daily loss limit** in the configuration to limit downside
6. **Start small** - test with small position sizes before scaling up

## Performance Metrics Tracked

- Total trades, win rate
- Total PnL and ROI
- Sharpe ratio (annualized)
- Maximum drawdown
- Performance breakdown by regime
- Trade history with timestamps and execution prices

## Requirements for Local Run (without Docker)

- Python 3.11+
- Node.js 18+
- `pip install -r backend/requirements.txt`
- `cd frontend && npm install`

## Development

```bash
# Backend dev
cd backend
source venv/bin/activate  # if using virtualenv
uvicorn app.main:app --reload --port 8000

# Frontend dev
cd frontend
npm run dev
```

## References & Inspiration

- Fincept Terminal (reference for UI patterns)
- OpenStock (reference for charting)
- Binance API Documentation (2025)
- "Adaptive Markets" by Andrew Lo
- "Machine Learning for Asset Management" 2025 research

## License

MIT

## Disclaimer

This is for educational purposes. Trading cryptocurrencies carries significant risk. Always do your own research before trading. Use at your own risk.
