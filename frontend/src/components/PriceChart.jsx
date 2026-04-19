import React from 'react'
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { CandlestickChart } from 'recharts'

const PriceChart = ({ ohlcv, analysis }) => {
  const data = ohlcv.map(candle => ({
    ...candle,
    date: new Date(candle.timestamp).toLocaleDateString(),
    time: new Date(candle.timestamp).toLocaleTimeString(),
  }))

  const currentPrice = analysis?.current_price

  return (
    <div className="bg-slate-800 rounded-xl p-4 border border-slate-700">
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-semibold">Price Chart (1h)</h3>
        {currentPrice && (
          <span className="text-xl font-mono font-bold">
            ${currentPrice.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </span>
        )}
      </div>
      <div className="h-[400px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <defs>
              <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis
              dataKey="date"
              stroke="#94a3b8"
              tick={{fill: '#94a3b8'}}
              minTickGap={30}
            />
            <YAxis
              stroke="#94a3b8"
              tick={{fill: '#94a3b8'}}
              domain={['auto', 'auto']}
              tickFormatter={(value) => value.toLocaleString()}
            />
            <Tooltip
              contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }}
              labelStyle={{ color: '#f1f5f9' }}
              formatter={(value) => [`$${value.toFixed(2)}`, 'Price']}
            />
            <Area
              type="monotone"
              dataKey="close"
              stroke="#3b82f6"
              strokeWidth={2}
              fillOpacity={1}
              fill="url(#colorPrice)"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
      {analysis?.stop_loss_price && (
        <div className="mt-3 flex items-center gap-2 text-sm text-slate-400">
          <span>Suggested Stop-Loss:</span>
          <span className="font-mono text-red-400 font-semibold">
            ${analysis.stop_loss_price.toFixed(2)}
          </span>
        </div>
      )}
    </div>
  )
}

export default PriceChart
