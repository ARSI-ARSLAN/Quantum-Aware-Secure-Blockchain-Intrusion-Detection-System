import { useState } from 'react'
import api from '../api/axios'
import { Gamepad2, Zap, Syringe, Bug, CheckCircle } from 'lucide-react'
import toast from 'react-hot-toast'

const SIMULATIONS = [
  {
    id: 'dos',
    title: 'DoS Attack',
    icon: '💥',
    color: 'red',
    description: 'High-volume packet flood simulation targeting industrial control endpoints',
    borderColor: 'border-red-500/30',
    bgColor: 'bg-red-500/5',
    hoverBg: 'hover:bg-red-500/10',
    iconBg: 'bg-red-500/20',
    textColor: 'text-red-400',
    btnClass: 'bg-red-500/20 text-red-400 border border-red-500/30 hover:bg-red-500/30'
  },
  {
    id: 'injection',
    title: 'SQL Injection',
    icon: '💉',
    color: 'orange',
    description: 'Credential injection attempt simulation against authentication systems',
    borderColor: 'border-orange-500/30',
    bgColor: 'bg-orange-500/5',
    hoverBg: 'hover:bg-orange-500/10',
    iconBg: 'bg-orange-500/20',
    textColor: 'text-orange-400',
    btnClass: 'bg-orange-500/20 text-orange-400 border border-orange-500/30 hover:bg-orange-500/30'
  },
  {
    id: 'malware',
    title: 'Malware Injection',
    icon: '🦠',
    color: 'purple',
    description: 'Malicious payload propagation simulation across IIoT network nodes',
    borderColor: 'border-purple-500/30',
    bgColor: 'bg-purple-500/5',
    hoverBg: 'hover:bg-purple-500/10',
    iconBg: 'bg-purple-500/20',
    textColor: 'text-purple-400',
    btnClass: 'bg-purple-500/20 text-purple-400 border border-purple-500/30 hover:bg-purple-500/30'
  },
  {
    id: 'normal',
    title: 'Normal Traffic',
    icon: '✅',
    color: 'green',
    description: 'Baseline normal industrial traffic for calibration and validation',
    borderColor: 'border-emerald-500/30',
    bgColor: 'bg-emerald-500/5',
    hoverBg: 'hover:bg-emerald-500/10',
    iconBg: 'bg-emerald-500/20',
    textColor: 'text-emerald-400',
    btnClass: 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-500/30'
  }
]

const PROTOCOL_MAP = { 0: 'TCP', 1: 'UDP', 2: 'HTTP', 3: 'MQTT' }

export default function Simulate() {
  const [loadingId, setLoadingId] = useState(null)
  const [result, setResult] = useState(null)

  const runSimulation = async (sim) => {
    setLoadingId(sim.id)
    setResult(null)
    try {
      const res = await api.post('/simulate', { attack_type: sim.id })
      setResult(res.data)

      if (res.data.is_threat) {
        toast(`⚠️ ${res.data.prediction} detected! Confidence: ${(res.data.confidence * 100).toFixed(1)}%`, {
          icon: '🚨',
          style: { borderLeft: '4px solid #ef4444' }
        })
      } else {
        toast.success(`✅ Normal traffic confirmed (${(res.data.confidence * 100).toFixed(1)}% confidence)`)
      }
    } catch (err) {
      toast.error('Simulation failed: ' + (err.response?.data?.detail || 'Unknown error'))
    } finally {
      setLoadingId(null)
    }
  }

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="page-title flex items-center gap-2">
          <Gamepad2 className="w-6 h-6 text-neon-green" />
          Attack Simulation Engine
        </h1>
        <p className="page-subtitle">Inject synthetic traffic to test the detection pipeline</p>
      </div>

      {/* Simulation Cards 2x2 */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {SIMULATIONS.map((sim) => (
          <div key={sim.id}
            className={`glass-card p-6 ${sim.borderColor} ${sim.bgColor} ${sim.hoverBg} transition-all duration-300`}>
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className={`w-12 h-12 ${sim.iconBg} rounded-xl flex items-center justify-center text-2xl`}>
                  {sim.icon}
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-gray-100">{sim.title}</h3>
                  <p className="text-xs text-gray-500 mt-0.5">{sim.id.toUpperCase()} Simulation</p>
                </div>
              </div>
            </div>
            <p className="text-sm text-gray-400 mb-5">{sim.description}</p>
            <button
              onClick={() => runSimulation(sim)}
              disabled={loadingId !== null}
              className={`w-full py-2.5 rounded-lg font-semibold text-sm transition-all duration-200 
                         flex items-center justify-center gap-2 ${sim.btnClass}
                         disabled:opacity-40 disabled:cursor-not-allowed active:scale-[0.98]`}
            >
              {loadingId === sim.id ? (
                <>
                  <div className="w-4 h-4 border-2 border-current/30 border-t-current rounded-full animate-spin" />
                  Running Simulation...
                </>
              ) : (
                <>
                  <Zap className="w-4 h-4" />
                  Launch Simulation
                </>
              )}
            </button>
          </div>
        ))}
      </div>

      {/* Result Panel */}
      {result && (
        <div className={`glass-card p-6 animate-fade-in ${
          result.is_threat ? 'border-red-500/30 bg-red-500/5' : 'border-emerald-500/30 bg-emerald-500/5'
        }`}>
          <div className="flex items-center gap-3 mb-4">
            <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
              result.is_threat ? 'bg-red-500/20' : 'bg-emerald-500/20'
            }`}>
              {result.is_threat ? '🚨' : '✅'}
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-100">Simulation Result</h3>
              <p className={`text-sm font-medium ${result.is_threat ? 'text-red-400' : 'text-emerald-400'}`}>
                {result.prediction} — {(result.confidence * 100).toFixed(1)}% confidence
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Prediction Info */}
            <div>
              <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">Prediction Details</h4>
              <div className="space-y-2">
                <ResultRow label="Classification" value={result.prediction} />
                <ResultRow label="Confidence" value={`${(result.confidence * 100).toFixed(2)}%`} />
                <ResultRow label="Threat Status" value={result.is_threat ? '🔴 THREAT' : '🟢 SAFE'} />
                <ResultRow label="Device ID" value={result.device_id} />
                <ResultRow label="Timestamp" value={new Date(result.timestamp).toLocaleString()} />
                {result.block_hash && (
                  <ResultRow label="Block Hash" value={`${result.block_hash.slice(0, 16)}...`} mono />
                )}
              </div>
            </div>

            {/* Packet Features */}
            {result.features && (
              <div>
                <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">Packet Features</h4>
                <div className="space-y-2">
                  <ResultRow label="Packet Size" value={`${result.features.packet_size} bytes`} />
                  <ResultRow label="Duration" value={`${result.features.duration}s`} />
                  <ResultRow label="Protocol" value={PROTOCOL_MAP[result.features.protocol] || result.features.protocol} />
                  <ResultRow label="Source Port" value={result.features.src_port} />
                  <ResultRow label="Dest Port" value={result.features.dst_port} />
                  <ResultRow label="Failed Attempts" value={result.features.failed_attempts} />
                  <ResultRow label="Login Flag" value={result.features.login_flag ? 'Yes' : 'No'} />
                  <ResultRow label="Request Rate" value={`${result.features.request_rate} req/s`} />
                  <ResultRow label="Entropy Score" value={result.features.entropy_score} />
                </div>
              </div>
            )}
          </div>

          {/* Probability Breakdown */}
          {result.all_probabilities && (
            <div className="mt-6 pt-4 border-t border-dark-700">
              <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">Probability Breakdown</h4>
              <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                {Object.entries(result.all_probabilities).map(([label, prob]) => (
                  <div key={label} className="text-center p-3 bg-dark-700/50 rounded-lg">
                    <div className="text-lg font-bold text-gray-100">{(prob * 100).toFixed(1)}%</div>
                    <div className="text-xs text-gray-500 mt-0.5">{label}</div>
                    <div className="mt-2 h-1.5 bg-dark-600 rounded-full overflow-hidden">
                      <div className="h-full bg-neon-green/60 rounded-full transition-all duration-500"
                        style={{ width: `${prob * 100}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function ResultRow({ label, value, mono }) {
  return (
    <div className="flex items-center justify-between py-1.5 border-b border-dark-700/50 last:border-0">
      <span className="text-xs text-gray-500">{label}</span>
      <span className={`text-sm text-gray-300 ${mono ? 'font-mono text-xs' : ''}`}>{value}</span>
    </div>
  )
}
