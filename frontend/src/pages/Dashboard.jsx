import { useState, useEffect } from 'react'
import api from '../api/axios'
import StatCard from '../components/StatCard'
import AlertBadge from '../components/AlertBadge'
import LoadingSpinner from '../components/LoadingSpinner'
import {
  Activity, ShieldAlert, ShieldCheck, Target,
  Link2, CheckCircle2, AlertTriangle
} from 'lucide-react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, Legend
} from 'recharts'

const PIE_COLORS = ['#10b981', '#ef4444', '#f97316', '#8b5cf6', '#eab308']

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [analytics, setAnalytics] = useState(null)
  const [recentLogs, setRecentLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const fetchData = async () => {
    try {
      const [statsRes, analyticsRes, logsRes] = await Promise.all([
        api.get('/stats'),
        api.get('/analytics'),
        api.get('/logs?page=1&limit=5')
      ])
      setStats(statsRes.data)
      setAnalytics(analyticsRes.data)
      setRecentLogs(logsRes.data.logs)
      setError(null)
    } catch (err) {
      setError('Failed to load dashboard data')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 15000)
    return () => clearInterval(interval)
  }, [])

  if (loading) return <LoadingSpinner text="Loading dashboard..." />

  if (error) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <AlertTriangle className="w-12 h-12 text-accent-warning mx-auto mb-3" />
          <p className="text-gray-400">{error}</p>
          <button onClick={fetchData} className="btn-secondary mt-4">Retry</button>
        </div>
      </div>
    )
  }

  // Prepare chart data
  const dailyData = analytics?.daily_detections?.slice(-7) || []
  const attackDist = analytics?.attack_distribution || {}
  const pieData = Object.entries(attackDist)
    .filter(([k]) => k !== 'Normal')
    .map(([name, value]) => ({ name, value }))

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <StatCard
          title="Total Traffic"
          value={stats?.total_traffic?.toLocaleString() || '0'}
          icon={Activity}
          color="blue"
        />
        <StatCard
          title="Attacks Detected"
          value={stats?.attacks_detected?.toLocaleString() || '0'}
          icon={ShieldAlert}
          color="red"
        />
        <StatCard
          title="Normal Traffic"
          value={stats?.normal_traffic_pct || '0'}
          suffix="%"
          icon={ShieldCheck}
          color="green"
        />
        <StatCard
          title="Detection Accuracy"
          value={stats?.detection_accuracy || '0'}
          suffix="%"
          icon={Target}
          color="purple"
        />
        <StatCard
          title="Blockchain Records"
          value={stats?.blockchain_records?.toLocaleString() || '0'}
          icon={Link2}
          color="yellow"
        />
        <StatCard
          title="System Status"
          value={stats?.system_status || 'Unknown'}
          icon={CheckCircle2}
          color="neon"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Area Chart */}
        <div className="lg:col-span-3 glass-card p-5">
          <h3 className="text-sm font-semibold text-gray-300 mb-4">Detections — Last 7 Days</h3>
          <ResponsiveContainer width="100%" height={260}>
            <AreaChart data={dailyData}>
              <defs>
                <linearGradient id="gradGreen" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#00ff88" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#00ff88" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="date" tick={{ fill: '#6b7280', fontSize: 11 }}
                tickFormatter={(v) => v.slice(5)} />
              <YAxis tick={{ fill: '#6b7280', fontSize: 11 }} />
              <Tooltip
                contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #374151', borderRadius: '8px', fontSize: '12px' }}
                labelStyle={{ color: '#9ca3af' }}
                itemStyle={{ color: '#00ff88' }}
              />
              <Area type="monotone" dataKey="count" stroke="#00ff88" strokeWidth={2}
                fill="url(#gradGreen)" name="Attacks" />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Donut Chart */}
        <div className="lg:col-span-2 glass-card p-5">
          <h3 className="text-sm font-semibold text-gray-300 mb-4">Attack Distribution</h3>
          {pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%" cy="50%"
                  innerRadius={55} outerRadius={85}
                  paddingAngle={4}
                  dataKey="value"
                >
                  {pieData.map((_, i) => (
                    <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #374151', borderRadius: '8px', fontSize: '12px' }}
                />
                <Legend
                  wrapperStyle={{ fontSize: '11px', color: '#9ca3af' }}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[260px] text-gray-500 text-sm">
              No attack data yet. Run simulations to populate.
            </div>
          )}
        </div>
      </div>

      {/* Bottom Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Alerts */}
        <div className="lg:col-span-2 glass-card p-5">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold text-gray-300">Recent Alerts</h3>
            <span className="text-xs text-gray-500">Last 5 events</span>
          </div>
          {recentLogs.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-xs text-gray-500 border-b border-dark-700">
                    <th className="text-left py-2 font-medium">Time</th>
                    <th className="text-left py-2 font-medium">Device</th>
                    <th className="text-left py-2 font-medium">Type</th>
                    <th className="text-right py-2 font-medium">Confidence</th>
                  </tr>
                </thead>
                <tbody>
                  {recentLogs.map((log, i) => (
                    <tr key={i} className="table-row">
                      <td className="py-2.5 text-gray-400 text-xs font-mono">
                        {new Date(log.timestamp).toLocaleTimeString()}
                      </td>
                      <td className="py-2.5 text-gray-300">{log.device_id}</td>
                      <td className="py-2.5"><AlertBadge type={log.attack_type} /></td>
                      <td className="py-2.5 text-right font-mono text-gray-300">
                        {(log.confidence * 100).toFixed(1)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-gray-500 text-sm py-8 text-center">No alerts recorded yet</p>
          )}
        </div>

        {/* System Health */}
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-gray-300 mb-4">System Health</h3>
          <div className="space-y-4">
            <HealthItem label="ML Model" status="active" detail="GRU+RF Loaded" />
            <HealthItem label="Blockchain" status="active" detail={`${stats?.blockchain_records || 0} blocks`} />
            <HealthItem label="Database" status="active" detail="SQLite Connected" />
            <HealthItem label="API Server" status="active" detail="Uvicorn Running" />
            <HealthItem label="Threat Engine" status="active" detail="Real-time Active" />
          </div>
        </div>
      </div>
    </div>
  )
}

function HealthItem({ label, status, detail }) {
  return (
    <div className="flex items-center justify-between py-2 border-b border-dark-700 last:border-0">
      <div className="flex items-center gap-2">
        <span className={`status-dot ${status === 'active' ? 'bg-neon-green animate-pulse' : 'bg-accent-danger'}`} />
        <span className="text-sm text-gray-300">{label}</span>
      </div>
      <span className="text-xs text-gray-500">{detail}</span>
    </div>
  )
}
