import React, { useState, useEffect } from 'react'
import { LineChart, Line, CandlestickChart, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, AreaChart, Area } from 'recharts'
import { TrendingUp, TrendingDown, Activity, Wallet, Download, BarChart3, Settings, AlertCircle, Bullseye } from 'lucide-react'
import axios from 'axios'
import PriceChart from './components/PriceChart'
import MarketStatus from './components/MarketStatus'
import PerformanceCard from './components/PerformanceCard'
import TradeHistory from './components/TradeHistory'

function App() {
  const [analysis, setAnalysis] = useState(null)
  const [ohlcv, setOhlcv] = useState([])
  const [performance, setPerformance] = useState(null)
  const [trades, setTrades] = useState([])
  const [balance, setBalance] = useState(null)
  const [loading, setLoading] = useState(true)
  const [symbol, setSymbol] = useState('BTC/USDT')

  const API_BASE = import.meta.env.VITE_API_BASE || '/api'

  const fetchData = async () => {
    setLoading(true)
    try {
      const [analysisRes, ohlcvRes, perfRes, tradesRes, balanceRes] = await Promise.all([
        axios.get(`${API_BASE}/analysis/${symbol}`),
        axios.get(`${API_BASE}/history/ohlcv/${symbol}`),
        axios.get(`${API_BASE}/performance`),
        axios.get(`${API_BASE}/trades`, { params: { include_mock: true } }),
        axios.get(`${API_BASE}/balance`)
      ])

      setAnalysis(analysisRes.data)
      setOhlcv(ohlcvRes.data)
      setPerformance(perfRes.data)
      setTrades(tradesRes.data)
      setBalance(balanceRes.data)
    } catch (err) {
      console.error('Failed to fetch data:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
    // Refresh every 60 seconds
    const interval = setInterval(fetchData, 60000)
    return () => clearInterval(interval)
  }, [symbol])

  const handleExportCSV = () => {
    window.location.href = `${API_BASE}/export/trades/csv`
  }

  const handleExecuteOrder = async (side, amount) => {
    if (!analysis) return
    try {
      await axios.post(`${API_BASE}/order/execute`, null, {
        params: {
          symbol,
          side,
          amount,
          regime: analysis.regime,
          signal_confidence: analysis.regime_probability[analysis.regime]
        }
      })
      fetchData()
    } catch (err) {
      console.error('Failed to execute order:', err)
      alert('Failed to execute order: ' + err.response?.data?.detail)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen card-gradient flex items-center justify-center">
        <div className="text-center">
          <Activity className="animate-spin mx-auto w-12 h-12 text-blue-500 mb-4" />
          <p className="text-slate-400">Loading market data...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/50 backdrop-blur">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Bullseye className="w-8 h-8 text-blue-500" />
              <div>
                <h1 className="text-xl font-bold">Binance Hermes Agent</h1>
                <p className="text-xs text-slate-400">AI-Powered Adaptive Trading</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <select
                value={symbol}
                onChange={(e) => setSymbol(e.target.value)}
                className="bg-slate-800 border border-slate-700 rounded px-3 py-1 text-sm"
              >
                <option value="BTC/USDT">BTC/USDT</option>
                <option value="ETH/USDT">ETH/USDT</option>
                <option value="SOL/USDT">SOL/USDT</option>
                <option value="BNB/USDT">BNB/USDT</option>
              </select>
              <button
                onClick={fetchData}
                className="bg-blue-600 hover:bg-blue-700 px-4 py-1 rounded text-sm font-medium transition"
              >
                Refresh
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Market Status & Analysis */}
          <div className="lg:col-span-1 space-y-6">
            {analysis && <MarketStatus analysis={analysis} />}

            {balance && (
              <div className="bg-slate-800 rounded-xl p-4 border border-slate-700">
                <div className="flex items-center gap-2 mb-3">
                  <Wallet className="w-4 h-4 text-slate-400" />
                  <h3 className="font-semibold">Account Balance</h3>
                </div>
                <div className="space-y-2">
                  {Object.entries(balance).map(([currency, data]) => (
                    <div key={currency} className="flex justify-between items-center">
                      <span className="text-slate-400 text-sm">{currency}</span>
                      <span className="font-mono font-medium">{data.free.toFixed(4)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {performance && <PerformanceCard performance={performance} />}

            {/* Quick Actions */}
            {analysis && (
              <div className="bg-slate-800 rounded-xl p-4 border border-slate-700">
                <h3 className="font-semibold mb-3">Quick Actions</h3>
                <div className="space-y-2">
                  {analysis.trading_signal === 'buy' && (
                    <button
                      onClick={() => handleExecuteOrder('buy', analysis.suggested_position_size)}
                      className="w-full bg-green-600 hover:bg-green-700 py-2 rounded font-medium transition flex items-center justify-center gap-2"
                    >
                      <TrendingUp className="w-4 h-4" />
                      Execute Buy ({analysis.suggested_position_size.toFixed(4)} BTC)
                    </button>
                  )}
                  {analysis.trading_signal === 'sell' && (
                    <button
                      onClick={() => handleExecuteOrder('sell', analysis.suggested_position_size)}
                      className="w-full bg-red-600 hover:bg-red-700 py-2 rounded font-medium transition flex items-center justify-center gap-2"
                    >
                      <TrendingDown className="w-4 h-4" />
                      Execute Sell
                    </button>
                  )}
                  {analysis.trading_signal === 'close' && (
                    <button
                      onClick={() => handleExecuteOrder('sell', balance?.BTC?.free || 0)}
                      className="w-full bg-orange-600 hover:bg-orange-700 py-2 rounded font-medium transition"
                    >
                      Close All Positions
                    </button>
                  )}
                </div>
              </div>
            )}
          </div>

          {/* Right Column - Chart & Trade History */}
          <div className="lg:col-span-2 space-y-6">
            {/* Price Chart */}
            <PriceChart ohlcv={ohlcv} analysis={analysis} />

            {/* Trade History */}
            <div className="bg-slate-800 rounded-xl p-4 border border-slate-700">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-2">
                  <BarChart3 className="w-4 h-4 text-slate-400" />
                  <h3 className="font-semibold">Trade History</h3>
                </div>
                <button
                  onClick={handleExportCSV}
                  className="flex items-center gap-1 text-sm bg-slate-700 hover:bg-slate-600 px-3 py-1 rounded transition"
                >
                  <Download className="w-3 h-3" />
                  Export CSV
                </button>
              </div>
              <TradeHistory trades={trades} />
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800 py-4 mt-8">
        <div className="container mx-auto px-4 text-center text-slate-500 text-sm">
          <p>Binance Hermes Agent - Autonomous AI Trading • Mock Mode: {window.location.href.includes('mock') || process.env.MOCK_MODE === 'true' ? 'ON' : 'OFF'}</p>
        </div>
      </footer>
    </div>
  )
}

export default App
