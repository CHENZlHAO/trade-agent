import io
import time
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from typing import List, Dict, Optional
from io import BytesIO

from ..models.schemas import (
    MarketAnalysis,
    PerformanceSummary,
    TradeRecord,
    DataExportRequest,
    MarketRegime,
    TradingSignal,
    OrderSide,
    OrderType,
)
from ..core.config import settings
from ..services import (
    binance_client,
    adaptive_strategy,
    strategy_optimizer,
    lunarcrush_client,
    trade_database,
    notification_service,
)

router = APIRouter(prefix="/api", tags=["trading"])


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    is_connected = binance_client().check_connection()
    return {
        "status": "healthy",
        "mock_mode": settings.mock_mode,
        "binance_connected": is_connected,
        "timestamp": int(time.time())
    }


@router.get("/analysis/{symbol}")
async def get_market_analysis(symbol: str = "BTC/USDT") -> Dict:
    """Get current market analysis including regime detection and trading signal"""
    try:
        # Fetch OHLCV data
        ohlcv = binance_client().fetch_ohlcv(symbol, limit=100)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])

        # Get strategy analysis
        regime, regime_probs, signal, analysis_result, stop_loss = adaptive_strategy().analyze(df)

        # Get social sentiment
        sentiment = await lunarcrush_client().get_sentiment_for_symbol(symbol)

        current_price = analysis_result['current_price']

        response = {
            "symbol": symbol,
            "current_price": current_price,
            "regime": regime,
            "regime_probability": regime_probs,
            "rsi": analysis_result['rsi'],
            "adx": analysis_result['adx'],
            "atr": analysis_result['atr'],
            "trading_signal": signal,
            "suggested_position_size": analysis_result['suggested_position_size'],
            "stop_loss_price": stop_loss,
            "social_sentiment": sentiment,
            "timestamp": int(time.time() * 1000),
        }

        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/order/execute")
async def execute_order(
    symbol: str,
    side: OrderSide,
    amount: float,
    regime: MarketRegime,
    signal_confidence: float = 0.5,
) -> Dict:
    """Execute a trading order"""
    try:
        current_price = binance_client().fetch_ticker(symbol)['last']

        if side == OrderSide.BUY:
            result = binance_client().create_market_buy(symbol, amount)
        else:
            result = binance_client().create_market_sell(symbol, amount)

        # Record trade in database
        trade = TradeRecord(
            id=result.get('id'),
            symbol=symbol,
            side=side,
            order_type=OrderType.MARKET,
            price=current_price,
            amount=amount,
            cost=current_price * amount,
            fee=result.get('fee', 0),
            timestamp=int(time.time()),
            regime=regime,
            strategy="adaptive-" + regime.value,
            signal_confidence=signal_confidence,
            is_mock=settings.mock_mode
        )
        trade_database().add_trade(trade)

        # Send notification
        notification_service().send_trade_execution(
            side.value, symbol, amount, current_price, regime.value
        )

        return {
            "success": True,
            "order": result,
            "trade_record": trade.dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trades", response_model=List[Dict])
async def get_trade_history(include_mock: bool = True):
    """Get all trade history"""
    trades = trade_database().get_all_trades(include_mock=include_mock)
    return trades


@router.get("/performance", response_model=PerformanceSummary)
async def get_performance_summary():
    """Get current performance summary"""
    return strategy_optimizer().analyze_performance().dict()


@router.get("/optimization/suggestions")
async def get_optimization_suggestions():
    """Get parameter optimization suggestions"""
    return strategy_optimizer().get_optimization_summary()


@router.get("/history/ohlcv/{symbol}")
async def get_ohlcv_history(symbol: str = "BTC/USDT", limit: int = 100):
    """Get OHLCV history for charting"""
    ohlcv = binance_client().fetch_ohlcv(symbol, limit=limit)
    return [
        {
            "timestamp": candle[0],
            "open": candle[1],
            "high": candle[2],
            "low": candle[3],
            "close": candle[4],
            "volume": candle[5]
        }
        for candle in ohlcv
    ]


@router.get("/balance")
async def get_account_balance():
    """Get current account balance"""
    balance = binance_client().get_balance()
    # Filter non-zero balances
    filtered = {}
    for currency in ['USDT', 'BTC', 'ETH', 'BNB']:
        if currency in balance:
            total = balance[currency].get('total', 0)
            if total > 0:
                filtered[currency] = {
                    'total': total,
                    'free': balance[currency].get('free', 0)
                }
    return filtered


@router.post("/export/trades")
async def export_trades(request: DataExportRequest):
    """Export trade history to Excel file"""
    output_path = f"/tmp/binance_hermes_trades_{int(time.time())}.xlsx"
    trade_database().export_to_excel(output_path, include_mock=request.include_mock)
    return FileResponse(
        output_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=f"binance_hermes_trades_{int(time.time())}.xlsx"
    )


@router.get("/export/trades/csv")
async def export_trades_csv():
    """Export trade history as CSV"""
    df = trade_database().get_trades_as_dataframe(include_mock=True)
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    response = StreamingResponse(
        iter([stream.getvalue()]),
        media_type="text/csv"
    )
    response.headers["Content-Disposition"] = f"attachment; filename=binance_hermes_trades_{int(time.time())}.csv"
    return response
