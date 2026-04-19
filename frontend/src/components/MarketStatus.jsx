import React from 'react'
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts'
import { AlertCircle } from 'lucide-react'

const MarketStatus = ({ analysis }) => {
  const { regime, regime_probability, rsi, adx, atr, trading_signal, social_sentiment } = analysis

  const getRegimeClass = (regime) => {
    if (regime === 'bullish') return 'status-bull'
    if (regime === 'bearish') return 'status-bear'
    return 'status-sideways'
  }

  const getSignalColor = (signal) => {
    if (signal === 'buy') return 'bg-green-500'
    if (signal === 'sell' || signal === 'close') return 'bg-red-500'
    return 'bg-yellow-500'
  }

  const getSignalText = (signal) => {
    return signal.charAt(0).toUpperCase() + signal.slice(1)
  }

  const pieData = Object.entries(regime_probability).map(([key, value]) => ({
    name: key.charAt(0).toUpperCase() + key.slice(1),
    value: value * 100
  }))

  const COLORS = {
    bullish: '#10b981',
    bearish: '#ef4444',
    sideways: '#f59e0b'
  }

  return (
    <div className={`rounded-xl p-4 border ${getRegimeClass(regime)} bg-slate-800`}>
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-semibold text-lg">Market Status</h3>
        <span className={`px-3 py-1 rounded-full text-sm font-semibold border ${getRegimeClass(regime)}`}>
          {regime.charAt(0).toUpperCase() + regime.slice(1)}
        </span>
      </div>

      {/* Regime Probabilities */}
      <div className="mb-4 h-[120px]">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={pieData}
              cx="50%"
              cy="50%"
              innerRadius={30}
              outerRadius={45}
              paddingAngle={5}
              dataKey="value"
            >
              {pieData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[entry.name.toLowerCase()]} />
              ))}
            </Pie>
            <Tooltip
              formatter={(value) => [`${value.toFixed(1)}%`, 'Probability']}
              contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569' }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>

      {/* Technical Indicators */}
      <div className="space-y-3">
        <div>
          <div className="flex justify-between text-sm mb-1">
            <span className="text-slate-400">RSI ({rsi.toFixed(1)})</span>
          </div>
          <div className="w-full bg-slate-700 rounded-full h-2">
            <div
              className={`h-2 rounded-full ${
                rsi > 70 ? 'bg-red-500' : rsi < 30 ? 'bg-green-500' : 'bg-blue-500'
              }`}
              style={{ width: `${Math.min(100, rsi)}%` }}
            />
          </div>
        </div>

        <div>
          <div className="flex justify-between text-sm mb-1">
            <span className="text-slate-400">ADX ({adx.toFixed(1)})</span>
            <span className={adx > 25 ? 'text-green-400' : 'text-slate-400'}>
              {adx > 25 ? 'Strong Trend' : 'Weak Trend'}
            </span>
          </div>
          <div className="w-full bg-slate-700 rounded-full h-2">
            <div
              className={`h-2 rounded-full ${adx > 25 ? 'bg-green-500' : 'bg-slate-500'}`}
              style={{ width: `${Math.min(100, adx * 2)}%` }}
            />
          </div>
        </div>

        <div className="flex items-center justify-between py-2">
          <span className="text-sm text-slate-400">Trading Signal</span>
          <span className={`px-2 py-1 rounded text-xs font-semibold text-white ${getSignalColor(trading_signal)}`}>
            {getSignalText(trading_signal)}
          </span>
        </div>

        {/* Social Sentiment */}
        {social_sentiment?.galaxy_score && (
          <div className="border-t border-slate-700 pt-3 mt-2">
            <div className="flex justify-between items-center">
              <span className="text-sm text-slate-400">Galaxy Score</span>
              <span className="font-mono font-bold text-blue-400">
                {social_sentiment.galaxy_score}/100
              </span>
            </div>
            {social_sentiment.volume_change_24h && (
              <div className="flex justify-between items-center mt-1">
                <span className="text-sm text-slate-400">24h Volume Change</span>
                <span className={social_sentiment.volume_change_24h > 0 ? 'text-green-400' : 'text-red-400'}>
                  {social_sentiment.volume_change_24h > 0 ? '+' : ''}
                  {social_sentiment.volume_change_24h.toFixed(1)}%
                </span>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default MarketStatus
