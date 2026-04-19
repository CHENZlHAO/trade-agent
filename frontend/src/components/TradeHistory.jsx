import React from 'react'

const TradeHistory = ({ trades }) => {
  if (!trades || trades.length === 0) {
    return (
      <div className="text-center py-8 text-slate-400">
        <p>No trades yet</p>
      </div>
    )
  }

  const formatDate = (timestamp) => {
    return new Date(timestamp * 1000).toLocaleString()
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-slate-700 text-slate-400">
            <th className="text-left py-2">Date</th>
            <th className="text-left py-2">Symbol</th>
            <th className="text-left py-2">Side</th>
            <th className="text-right py-2">Price</th>
            <th className="text-right py-2">Amount</th>
            <th className="text-left py-2">Regime</th>
            <th className="text-right py-2">PnL</th>
          </tr>
        </thead>
        <tbody>
          {trades.slice(0, 10).map((trade, index) => (
            <tr key={index} className="border-b border-slate-700/50">
              <td className="py-2 text-slate-400">{formatDate(trade.timestamp)}</td>
              <td className="py-2 font-medium">{trade.symbol}</td>
              <td className="py-2">
                <span className={`px-2 py-0.5 rounded text-xs font-semibold ${
                  trade.side === 'buy'
                    ? 'bg-green-500/20 text-green-400'
                    : 'bg-red-500/20 text-red-400'
                }`}>
                  {trade.side.toUpperCase()}
                </span>
                {trade.is_mock && (
                  <span className="ml-1 px-1.5 py-0.5 bg-blue-500/20 text-blue-300 rounded text-xs">MOCK</span>
                )}
              </td>
              <td className="py-2 text-right font-mono">${trade.price.toFixed(2)}</td>
              <td className="py-2 text-right font-mono">{trade.amount.toFixed(4)}</td>
              <td className="py-2">
                <span className={`px-2 py-0.5 rounded text-xs ${
                  trade.regime === 'bullish' ? 'bg-green-500/20 text-green-400' :
                  trade.regime === 'bearish' ? 'bg-red-500/20 text-red-400' :
                  'bg-yellow-500/20 text-yellow-400'
                }`}>
                  {trade.regime}
                </span>
              </td>
              <td className="py-2 text-right">
                {trade.pnl !== null ? (
                  <span className={`font-mono font-semibold ${
                    trade.pnl >= 0 ? 'text-green-400' : 'text-red-400'
                  }`}>
                    {trade.pnl >= 0 ? '+' : ''}${trade.pnl.toFixed(2)}
                  </span>
                ) : (
                  <span className="text-slate-500">-</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {trades.length > 10 && (
        <p className="text-center text-slate-500 text-xs mt-3">
          Showing 10 most recent trades. Export for full history.
        </p>
      )}
    </div>
  )
}

export default TradeHistory
