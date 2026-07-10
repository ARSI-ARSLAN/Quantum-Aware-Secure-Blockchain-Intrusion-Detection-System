import { useState, useEffect } from 'react'
import api from '../api/axios'
import LoadingSpinner from '../components/LoadingSpinner'
import { BarChart3, AlertTriangle } from 'lucide-react'
import {
  PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer,
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  BarChart, Bar
} from 'recharts'

const PIE_COLORS = ['#ef4444', '#f97316', '#8b5cf6', '#eab308']
const PROTOCOL_COLORS = { TCP: '#3b82f6', UDP: '#8b5cf6', HTTP: '#00ff88', MQTT: '#f59e0b' }

export default function Analytics() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const res = await api.get('/analytics')
        setData(res.data)
      } catch {
        setError('Failed to load analytics')
      } finally {
        setLoading(false)
      }
    }
    fetchAnalytics()
  }, [])

  if (loading) return <LoadingSpinner text="Loading analytics..." />
  if (error) return (
    <div className="flex items-center justify-center h-64">
      <div className="text-center">
        <AlertTriangle className="w-12 h-12 text-accent-warning mx-auto mb-3" />
        <p className="text-gray-400">{error}</p>
      </div>
    </div>
  )

  // Prepare pie data (exclude Normal)
  const attackPie = Object.entries(data.attack_distribution || {})
    .filter(([k]) => k !== 'Normal')
    .map(([name, value]) => ({ name, value }))

  // Protocol bar data
  const protocolBar = Object.entries(data.protocol_usage || {})
    .map(([name, value]) => ({ name, value, fill: PROTOCOL_COLORS[name] || '#6b7280' }))

  // Daily detection data (last 30 days)
  const dailyData = (data.daily_detections || []).map(d => ({
    ...d,
    date: d.date.slice(5) // MM-DD
  }))

  // Accuracy over time
  const accuracyData = (data.accuracy_over_time || []).map(d => ({
    ...d,
    date: d.date.slice(5)
  }))

  // Summary calculations
  const totalAnalyzed = Object.values(data.attack_distribution || {}).reduce((a, b) => a + b, 0)
  const threatsFound = totalAnalyzed - (data.attack_distribution?.['Normal'] || 0)
  const avgConfidence = data.accuracy_over_time?.length
    ? (data.accuracy_over_time.reduce((a, b) => a + b.accuracy, 0) / data.accuracy_over_time.length).toFixed(1)
    : '0.0'

  const tooltipStyle = {
    contentStyle: { backgroundColor: '#1f2937', border: '1px solid #374151', borderRadius: '8px', fontSize: '12px' },
    labelStyle: { color: '#9ca3af' }
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="page-title flex items-center gap-2">
          <BarChart3 className="w-6 h-6 text-neon-green" />
          Analytics Dashboard
        </h1>
        <p className="page-subtitle">Comprehensive threat analysis and performance metrics</p>
      </div>

      {/* Charts 2x2 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Pie Chart — Attack Distribution */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-gray-300 mb-4">Attack Type Distribution</h3>
          {attackPie.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie data={attackPie} cx="50%" cy="50%" outerRadius={100} paddingAngle={3} dataKey="value" label={({ name, percent }) => `${name} (${(percent * 100).toFixed(0)}%)`}>
                  {attackPie.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                </Pie>
                <Tooltip {...tooltipStyle} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[280px] text-gray-500 text-sm">No attack data available</div>
          )}
        </div>

        {/* Line Chart — Daily Detections */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-gray-300 mb-4">Daily Detections (30 Days)</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={dailyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="date" tick={{ fill: '#6b7280', fontSize: 10 }} interval={4} />
              <YAxis tick={{ fill: '#6b7280', fontSize: 11 }} />
              <Tooltip {...tooltipStyle} />
              <Line type="monotone" dataKey="count" stroke="#ef4444" strokeWidth={2} dot={{ r: 2, fill: '#ef4444' }} name="Threats" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Bar Chart — Protocol Usage */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-gray-300 mb-4">Protocol Usage</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={protocolBar}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="name" tick={{ fill: '#6b7280', fontSize: 11 }} />
              <YAxis tick={{ fill: '#6b7280', fontSize: 11 }} />
              <Tooltip {...tooltipStyle} />
              <Bar dataKey="value" radius={[6, 6, 0, 0]} name="Count">
                {protocolBar.map((entry, i) => <Cell key={i} fill={entry.fill} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Line Chart — Accuracy Over Time */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-gray-300 mb-4">Detection Accuracy Over Time</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={accuracyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="date" tick={{ fill: '#6b7280', fontSize: 10 }} interval={4} />
              <YAxis domain={[80, 100]} tick={{ fill: '#6b7280', fontSize: 11 }} />
              <Tooltip {...tooltipStyle} formatter={(v) => `${v}%`} />
              <Line type="monotone" dataKey="accuracy" stroke="#00ff88" strokeWidth={2} dot={{ r: 2, fill: '#00ff88' }} name="Accuracy" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-4">
        <SummaryCard label="Total Analyzed" value={totalAnalyzed.toLocaleString()} />
        <SummaryCard label="Threats Found" value={threatsFound.toLocaleString()} />
        <SummaryCard label="False Positive Rate" value={`${data.false_positive_rate || 0}%`} />
        <SummaryCard label="Avg Confidence" value={`${avgConfidence}%`} />
        <SummaryCard label="Model Accuracy" value={`${accuracyData[accuracyData.length - 1]?.accuracy || 0}%`} />
      </div>
    </div>
  )
}

function SummaryCard({ label, value }) {
  return (
    <div className="glass-card p-4 text-center">
      <p className="text-xl font-bold text-gray-100">{value}</p>
      <p className="text-xs text-gray-500 mt-1">{label}</p>
    </div>
  )
}
