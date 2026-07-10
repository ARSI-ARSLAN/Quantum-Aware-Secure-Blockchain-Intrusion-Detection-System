import { useState, useEffect, useRef } from 'react'
import api from '../api/axios'
import AlertBadge from '../components/AlertBadge'
import LoadingSpinner from '../components/LoadingSpinner'
import { Radio, Filter, Pause, Play } from 'lucide-react'

const PROTOCOL_MAP = { 0: 'TCP', 1: 'UDP', 2: 'HTTP', 3: 'MQTT' }

export default function LiveMonitor() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [paused, setPaused] = useState(false)
  const [filterType, setFilterType] = useState('all')
  const [filterProtocol, setFilterProtocol] = useState('all')
  const intervalRef = useRef(null)

  const fetchLatest = async () => {
    try {
      // Simulate live traffic by generating and predicting
      const types = ['normal', 'normal', 'normal', 'dos', 'injection', 'malware', 'suspicious', 'normal']
      const randomType = types[Math.floor(Math.random() * types.length)]
      const res = await api.post('/simulate', { attack_type: randomType })
      
      setEvents(prev => {
        const newEvent = {
          id: Date.now(),
          timestamp: res.data.timestamp,
          device_id: res.data.device_id,
          protocol: PROTOCOL_MAP[res.data.features?.protocol] || 'TCP',
          attack_type: res.data.prediction,
          confidence: res.data.confidence,
          is_threat: res.data.is_threat,
          block_hash: res.data.block_hash
        }
        return [newEvent, ...prev].slice(0, 50)
      })
      setLoading(false)
    } catch (err) {
      console.error('Monitor fetch error:', err)
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchLatest()
  }, [])

  useEffect(() => {
    if (!paused) {
      intervalRef.current = setInterval(fetchLatest, 3000)
    }
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [paused])

  const filtered = events.filter(e => {
    if (filterType !== 'all' && e.attack_type !== filterType) return false
    if (filterProtocol !== 'all' && e.protocol !== filterProtocol) return false
    return true
  })

  const getRowClass = (event) => {
    if (event.attack_type === 'Normal') return 'normal-row'
    if (event.attack_type === 'Suspicious Activity') return 'suspicious-row'
    return 'threat-row'
  }

  return (
    <div className="space-y-4 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium ${
            paused
              ? 'bg-accent-warning/10 text-accent-warning border border-accent-warning/20'
              : 'bg-red-500/10 text-red-400 border border-red-500/20'
          }`}>
            <span className={`w-2 h-2 rounded-full ${paused ? 'bg-accent-warning' : 'bg-red-400 animate-pulse'}`} />
            {paused ? 'PAUSED' : 'MONITORING ACTIVE'}
          </div>
          <button
            onClick={() => setPaused(!paused)}
            className="btn-secondary flex items-center gap-2 py-2 px-3 text-xs"
          >
            {paused ? <Play className="w-3.5 h-3.5" /> : <Pause className="w-3.5 h-3.5" />}
            {paused ? 'Resume' : 'Pause'}
          </button>
        </div>

        {/* Filters */}
        <div className="flex items-center gap-3">
          <Filter className="w-4 h-4 text-gray-500" />
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="input-field py-1.5 px-3 text-xs w-40"
          >
            <option value="all">All Types</option>
            <option value="Normal">Normal</option>
            <option value="DoS Attack">DoS Attack</option>
            <option value="Injection Attack">Injection</option>
            <option value="Malware">Malware</option>
            <option value="Suspicious Activity">Suspicious</option>
          </select>
          <select
            value={filterProtocol}
            onChange={(e) => setFilterProtocol(e.target.value)}
            className="input-field py-1.5 px-3 text-xs w-32"
          >
            <option value="all">All Protocols</option>
            <option value="TCP">TCP</option>
            <option value="UDP">UDP</option>
            <option value="HTTP">HTTP</option>
            <option value="MQTT">MQTT</option>
          </select>
        </div>
      </div>

      {/* Table */}
      <div className="glass-card overflow-hidden">
        {loading ? (
          <LoadingSpinner text="Initializing monitor..." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-dark-700/50 text-xs text-gray-500 uppercase tracking-wider">
                  <th className="text-left px-4 py-3 font-medium">Timestamp</th>
                  <th className="text-left px-4 py-3 font-medium">Device ID</th>
                  <th className="text-left px-4 py-3 font-medium">Protocol</th>
                  <th className="text-left px-4 py-3 font-medium">Status</th>
                  <th className="text-left px-4 py-3 font-medium">Confidence</th>
                  <th className="text-left px-4 py-3 font-medium">Type</th>
                  <th className="text-left px-4 py-3 font-medium">Action</th>
                </tr>
              </thead>
              <tbody>
                {filtered.length > 0 ? (
                  filtered.map((event) => (
                    <tr key={event.id} className={`table-row ${getRowClass(event)} animate-slide-in`}>
                      <td className="px-4 py-3 font-mono text-xs text-gray-400">
                        {new Date(event.timestamp).toLocaleTimeString()}
                      </td>
                      <td className="px-4 py-3 text-gray-300 font-medium">{event.device_id}</td>
                      <td className="px-4 py-3">
                        <span className="px-2 py-0.5 bg-dark-700 rounded text-xs font-mono text-gray-400">
                          {event.protocol}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <span className={`flex items-center gap-1.5 text-xs font-medium ${
                          event.is_threat ? 'text-red-400' : 'text-emerald-400'
                        }`}>
                          <span className={`w-1.5 h-1.5 rounded-full ${
                            event.is_threat ? 'bg-red-400' : 'bg-emerald-400'
                          }`} />
                          {event.is_threat ? 'THREAT' : 'SAFE'}
                        </span>
                      </td>
                      <td className="px-4 py-3 font-mono text-xs text-gray-300">
                        {(event.confidence * 100).toFixed(1)}%
                      </td>
                      <td className="px-4 py-3"><AlertBadge type={event.attack_type} /></td>
                      <td className="px-4 py-3">
                        {event.is_threat ? (
                          <span className="text-xs text-red-400 font-medium">⛔ Blocked</span>
                        ) : (
                          <span className="text-xs text-emerald-400 font-medium">✓ Allowed</span>
                        )}
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan="7" className="text-center py-12 text-gray-500">
                      No events match current filters
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Stats Footer */}
      <div className="flex items-center justify-between text-xs text-gray-500 px-1">
        <span>Showing {filtered.length} of {events.length} events</span>
        <span>Polling every 3 seconds</span>
      </div>
    </div>
  )
}
