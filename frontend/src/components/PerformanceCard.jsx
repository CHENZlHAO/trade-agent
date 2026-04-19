import React from 'react'
import { TrendingUp, TrendingDown } from 'lucide-react'

const PerformanceCard = ({ performance }) => {
  const {
    total_trades,
    winning_trades,
    losing_trades,
    win_rate,
    total_pnl,
    roi,
    sharpe_ratio,
    max_drawdown
  } = performance

  const isPositive = total_pnl >= 0

  return (
    <div className="bg-slate-800 rounded-xl p-4 border border-slate-700">
      <h3 className="font-semibold mb-3">Performance Summary</h3>

      <div className="grid grid-cols-2 gap-4">
        <div className="text-center p-3 bg-slate-700/50 rounded-lg">
          <p className="text-slate-400 text-xs mb-1">Total PnL</p>
          <p className={`text-2xl font-bold font-mono ${isPositive ? 'text-green-400' : 'text-red-400'}`}>
            {isPositive ? '+' : ''}${total_pnl?.toFixed(2)}
          </p>
        </div>

        <div className="text-center p-3 bg-slate-700/50 rounded-lg">
          <p className="text-slate-400 text-xs mb-1">ROI</p>
          <p className={`text-2xl font-bold font-mono ${isPositive ? 'text-green-400' : 'text-red-400'}`}>
            {isPositive ? '+' : ''}{roi?.toFixed(2)}%
          </p>
        </div>
      </div>

      <div className="mt-4 space-y-2">
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Total Trades</span>
          <span className="font-semibold">{total_trades}</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Win Rate</span>
          <span className="font-semibold">{(win_rate * 100).toFixed(1)}%</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Sharpe Ratio</span>
          <span className="font-semibold">{sharpe_ratio?.toFixed(2)}</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Max Drawdown</span>
          <span className="font-semibold text-red-400">{max_drawdown?.toFixed(2)}%</span>
        </div>
      </div>

      {/* Win / Loss Stats */}
      <div className="mt-4 grid grid-cols-2 gap-2">
        <div className="flex items-center gap-2 p-2 bg-green-500/10 rounded">
          <TrendingUp className="w-4 h-4 text-green-400" />
          <div>
            <p className="text-xs text-slate-400">Wins</p>
            <p className="font-bold text-green-400">{winning_trades}</p>
          </div>
        </div>
        <div className="flex items-center gap-2 p-2 bg-red-500/10 rounded">
          <TrendingDown className="w-4 h-4 text-red-400" />
          <div>
            <p className="text-xs text-slate-400">Losses</p>
            <p className="font-bold text-red-400">{losing_trades}</p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default PerformanceCard
