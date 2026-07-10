import { useState, useEffect } from 'react'
import api from '../api/axios'
import LoadingSpinner from '../components/LoadingSpinner'
import { Settings as SettingsIcon, Brain, Link2, Trash2, Download, AlertTriangle, CheckCircle2, RefreshCw, Server, Database, Zap, Shield, Activity } from 'lucide-react'
import toast from 'react-hot-toast'

const DATASET_INFO = {
  synthetic: {
    name: 'Synthetic IIoT',
    description: 'Generated industrial IoT traffic with 5 attack classes',
    icon: '🔬',
    color: 'from-purple-500 to-indigo-600',
    bgColor: 'bg-purple-500/10',
    borderColor: 'border-purple-500/30',
    textColor: 'text-purple-400',
    features: '9 features',
    source: 'Generated'
  },
  swat: {
    name: 'SWaT Testbed',
    description: 'Secure Water Treatment plant — real ICS sensor data',
    icon: '🏭',
    color: 'from-cyan-500 to-blue-600',
    bgColor: 'bg-cyan-500/10',
    borderColor: 'border-cyan-500/30',
    textColor: 'text-cyan-400',
    features: '51 sensors',
    source: 'iTrust Lab'
  },
  xiiotid: {
    name: 'X-IIoTID',
    description: 'Industrial IoT intrusion detection — network + system metrics',
    icon: '🌐',
    color: 'from-emerald-500 to-teal-600',
    bgColor: 'bg-emerald-500/10',
    borderColor: 'border-emerald-500/30',
    textColor: 'text-emerald-400',
    features: '59 features',
    source: 'Research Dataset'
  }
}

export default function Settings() {
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(true)
  const [threshold, setThreshold] = useState(0.75)
  const [retraining, setRetraining] = useState(false)
  const [trainingDataset, setTrainingDataset] = useState(null)
  const [resetting, setResetting] = useState(false)
  const [clearing, setClearing] = useState(false)
  const [switching, setSwitching] = useState(null)
  const [models, setModels] = useState([])
  const [activeDataset, setActiveDataset] = useState('synthetic')
  const [showRetrainModal, setShowRetrainModal] = useState(false)
  const [showResetModal, setShowResetModal] = useState(false)
  const [selectedTrainDataset, setSelectedTrainDataset] = useState('synthetic')
  const [exportFormat, setExportFormat] = useState('json')

  useEffect(() => {
    fetchHealth()
    fetchModels()
  }, [])

  const fetchHealth = async () => {
    try {
      const res = await api.get('/health')
      setHealth(res.data)
      if (res.data.active_dataset) {
        setActiveDataset(res.data.active_dataset)
      }
    } catch {
      toast.error('Failed to fetch system health')
    } finally {
      setLoading(false)
    }
  }

  const fetchModels = async () => {
    try {
      const res = await api.get('/models')
      setModels(res.data.models || [])
      setActiveDataset(res.data.active_dataset || 'synthetic')
    } catch {
      // Models endpoint might not be available yet
      console.log('Models endpoint not available')
    }
  }

  const handleRetrain = async (dataset) => {
    setShowRetrainModal(false)
    setRetraining(true)
    setTrainingDataset(dataset)
    try {
      const res = await api.post('/retrain', { dataset, sample_size: 50000 })
      toast.success(
        `${DATASET_INFO[dataset]?.name || dataset} model trained! Accuracy: ${(res.data.accuracy * 100).toFixed(1)}%`
      )
      fetchHealth()
      fetchModels()
    } catch (err) {
      toast.error('Training failed: ' + (err.response?.data?.detail || 'Unknown error'))
    } finally {
      setRetraining(false)
      setTrainingDataset(null)
    }
  }

  const handleSwitchModel = async (dataset) => {
    setSwitching(dataset)
    try {
      await api.post('/switch-model', { dataset })
      setActiveDataset(dataset)
      toast.success(`Switched to ${DATASET_INFO[dataset]?.name || dataset} model`)
      fetchHealth()
      fetchModels()
    } catch (err) {
      toast.error('Switch failed: ' + (err.response?.data?.detail || 'Model not trained yet'))
    } finally {
      setSwitching(null)
    }
  }

  const handleResetChain = async () => {
    setShowResetModal(false)
    setResetting(true)
    try {
      await api.post('/reset-chain')
      toast.success('Blockchain reset successfully')
      fetchHealth()
    } catch {
      toast.error('Reset failed')
    } finally {
      setResetting(false)
    }
  }

  const handleClearLogs = async () => {
    setClearing(true)
    try {
      await api.post('/clear-logs')
      toast.success('All logs cleared')
      fetchHealth()
    } catch {
      toast.error('Clear failed')
    } finally {
      setClearing(false)
    }
  }

  const handleExport = async () => {
    try {
      const res = await api.post('/export', { format: exportFormat }, { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data]))
      const link = document.createElement('a')
      link.href = url
      link.download = `qasb_ids_report.${exportFormat}`
      link.click()
      window.URL.revokeObjectURL(url)
      toast.success(`Report exported as ${exportFormat.toUpperCase()}`)
    } catch {
      toast.error('Export failed')
    }
  }

  if (loading) return <LoadingSpinner text="Loading settings..." />

  return (
    <div className="space-y-6 animate-fade-in max-w-5xl">
      <div>
        <h1 className="page-title flex items-center gap-2">
          <SettingsIcon className="w-6 h-6 text-neon-green" />
          System Settings
        </h1>
        <p className="page-subtitle">Manage models, datasets, blockchain, and system configuration</p>
      </div>

      {/* Section 1: Dataset & Model Management */}
      <div className="glass-card p-6">
        <div className="flex items-center justify-between mb-5">
          <div className="flex items-center gap-2">
            <Database className="w-5 h-5 text-neon-green" />
            <h2 className="text-base font-semibold text-gray-200">Dataset & Model Management</h2>
          </div>
          <div className="flex items-center gap-2 text-xs">
            <span className="text-gray-500">Active Model:</span>
            <span className="px-2.5 py-1 rounded-full bg-neon-green/10 text-neon-green font-medium border border-neon-green/20">
              {DATASET_INFO[activeDataset]?.icon} {DATASET_INFO[activeDataset]?.name || activeDataset}
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {Object.entries(DATASET_INFO).map(([key, info]) => {
            const model = models.find(m => m.dataset === key)
            const isTrained = model?.status === 'trained'
            const isActive = key === activeDataset
            const isTraining = retraining && trainingDataset === key
            const isSwitching = switching === key

            return (
              <div
                key={key}
                className={`relative rounded-xl border transition-all duration-300 overflow-hidden ${
                  isActive
                    ? `${info.borderColor} border-opacity-100 shadow-lg`
                    : 'border-dark-600 hover:border-dark-500'
                }`}
              >
                {/* Active badge */}
                {isActive && (
                  <div className={`absolute top-0 left-0 right-0 h-1 bg-gradient-to-r ${info.color}`} />
                )}

                <div className="p-4">
                  {/* Header */}
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-2.5">
                      <span className="text-2xl">{info.icon}</span>
                      <div>
                        <h3 className="text-sm font-semibold text-gray-200">{info.name}</h3>
                        <p className="text-xs text-gray-500 mt-0.5">{info.source}</p>
                      </div>
                    </div>
                    {isActive && (
                      <span className="px-2 py-0.5 rounded-full bg-neon-green/15 text-neon-green text-[10px] font-bold uppercase tracking-wider">
                        Active
                      </span>
                    )}
                  </div>

                  <p className="text-xs text-gray-400 mb-3 leading-relaxed">{info.description}</p>

                  {/* Stats */}
                  <div className="grid grid-cols-2 gap-2 mb-3">
                    <div className="bg-dark-700/50 rounded-lg p-2">
                      <p className="text-[10px] text-gray-500 uppercase tracking-wider">Accuracy</p>
                      <p className={`text-sm font-bold mt-0.5 ${
                        isTrained
                          ? model.accuracy >= 0.95 ? 'text-emerald-400'
                            : model.accuracy >= 0.85 ? 'text-yellow-400'
                            : 'text-red-400'
                          : 'text-gray-600'
                      }`}>
                        {isTrained ? `${(model.accuracy * 100).toFixed(1)}%` : '—'}
                      </p>
                    </div>
                    <div className="bg-dark-700/50 rounded-lg p-2">
                      <p className="text-[10px] text-gray-500 uppercase tracking-wider">Samples</p>
                      <p className="text-sm font-medium text-gray-300 mt-0.5">
                        {isTrained ? model.samples.toLocaleString() : '—'}
                      </p>
                    </div>
                    <div className="bg-dark-700/50 rounded-lg p-2">
                      <p className="text-[10px] text-gray-500 uppercase tracking-wider">Features</p>
                      <p className="text-sm font-medium text-gray-300 mt-0.5">
                        {isTrained ? model.num_features : info.features}
                      </p>
                    </div>
                    <div className="bg-dark-700/50 rounded-lg p-2">
                      <p className="text-[10px] text-gray-500 uppercase tracking-wider">Backend</p>
                      <p className="text-sm font-medium text-gray-300 mt-0.5 capitalize">
                        {isTrained ? model.backend : '—'}
                      </p>
                    </div>
                  </div>

                  {/* Training date */}
                  {isTrained && model.trained_at && model.trained_at !== 'never' && (
                    <p className="text-[10px] text-gray-500 mb-3">
                      Trained: {new Date(model.trained_at).toLocaleString()}
                    </p>
                  )}

                  {/* Actions */}
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleRetrain(key)}
                      disabled={retraining}
                      className={`flex-1 flex items-center justify-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium transition-all ${
                        isTraining
                          ? 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30'
                          : `${info.bgColor} ${info.textColor} border ${info.borderColor} hover:opacity-80`
                      }`}
                    >
                      {isTraining ? (
                        <>
                          <div className="w-3 h-3 border-2 border-yellow-400/30 border-t-yellow-400 rounded-full animate-spin" />
                          Training...
                        </>
                      ) : (
                        <>
                          <RefreshCw className="w-3 h-3" />
                          {isTrained ? 'Retrain' : 'Train'}
                        </>
                      )}
                    </button>

                    {isTrained && !isActive && (
                      <button
                        onClick={() => handleSwitchModel(key)}
                        disabled={switching !== null}
                        className="flex items-center justify-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-neon-green/10 text-neon-green border border-neon-green/20 hover:bg-neon-green/20 transition-all"
                      >
                        {isSwitching ? (
                          <div className="w-3 h-3 border-2 border-neon-green/30 border-t-neon-green rounded-full animate-spin" />
                        ) : (
                          <Zap className="w-3 h-3" />
                        )}
                        Activate
                      </button>
                    )}
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Section 2: Model Settings */}
      <div className="glass-card p-6">
        <div className="flex items-center gap-2 mb-5">
          <Brain className="w-5 h-5 text-purple-400" />
          <h2 className="text-base font-semibold text-gray-200">Model Settings</h2>
        </div>

        <div className="space-y-5">
          {/* Threshold slider */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-sm text-gray-400">Detection Threshold</label>
              <span className="text-sm font-mono text-neon-green">{threshold.toFixed(2)}</span>
            </div>
            <input
              type="range"
              min="0.5"
              max="0.95"
              step="0.05"
              value={threshold}
              onChange={(e) => setThreshold(parseFloat(e.target.value))}
              className="w-full h-2 bg-dark-700 rounded-lg appearance-none cursor-pointer
                         [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-4 
                         [&::-webkit-slider-thumb]:h-4 [&::-webkit-slider-thumb]:bg-neon-green 
                         [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:cursor-pointer"
            />
            <div className="flex justify-between text-xs text-gray-600 mt-1">
              <span>0.50 (Sensitive)</span>
              <span>0.95 (Conservative)</span>
            </div>
          </div>

          {/* Model info */}
          <div className="grid grid-cols-2 gap-4">
            <div className="bg-dark-700/50 rounded-lg p-3">
              <p className="text-xs text-gray-500">Active Model</p>
              <p className="text-sm font-medium text-gray-200 flex items-center gap-1.5 mt-1">
                <span className={`w-2 h-2 rounded-full ${health?.model === 'loaded' ? 'bg-neon-green' : 'bg-red-400'}`} />
                {health?.model === 'loaded'
                  ? `${DATASET_INFO[activeDataset]?.name || 'GRU+RF'} Loaded`
                  : 'Not Loaded'}
              </p>
            </div>
            <div className="bg-dark-700/50 rounded-lg p-3">
              <p className="text-xs text-gray-500">Architecture</p>
              <p className="text-sm font-medium text-gray-200 mt-1">GRU + Random Forest (Hybrid)</p>
            </div>
          </div>
        </div>
      </div>

      {/* Section 3: Blockchain Settings */}
      <div className="glass-card p-6">
        <div className="flex items-center gap-2 mb-5">
          <Link2 className="w-5 h-5 text-yellow-400" />
          <h2 className="text-base font-semibold text-gray-200">Blockchain Settings</h2>
        </div>

        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="bg-dark-700/50 rounded-lg p-3">
              <p className="text-xs text-gray-500">Total Blocks</p>
              <p className="text-sm font-medium text-gray-200 mt-1">{health?.total_blocks || 0}</p>
            </div>
            <div className="bg-dark-700/50 rounded-lg p-3">
              <p className="text-xs text-gray-500">Chain Integrity</p>
              <p className="text-sm font-medium mt-1 flex items-center gap-1.5">
                {health?.blockchain_valid ? (
                  <><CheckCircle2 className="w-4 h-4 text-emerald-400" /><span className="text-emerald-400">Valid</span></>
                ) : (
                  <><AlertTriangle className="w-4 h-4 text-red-400" /><span className="text-red-400">Invalid</span></>
                )}
              </p>
            </div>
          </div>

          <button
            onClick={() => setShowResetModal(true)}
            disabled={resetting}
            className="btn-danger flex items-center gap-2"
          >
            {resetting ? 'Resetting...' : (
              <><Trash2 className="w-4 h-4" /> Reset Blockchain</>
            )}
          </button>
        </div>
      </div>

      {/* Section 4: System */}
      <div className="glass-card p-6">
        <div className="flex items-center gap-2 mb-5">
          <Server className="w-5 h-5 text-blue-400" />
          <h2 className="text-base font-semibold text-gray-200">System</h2>
        </div>

        <div className="space-y-4">
          <div className="grid grid-cols-3 gap-4">
            <div className="bg-dark-700/50 rounded-lg p-3">
              <p className="text-xs text-gray-500">Uptime</p>
              <p className="text-sm font-mono text-gray-200 mt-1">{health?.uptime?.split('.')[0] || '—'}</p>
            </div>
            <div className="bg-dark-700/50 rounded-lg p-3">
              <p className="text-xs text-gray-500">DB Records</p>
              <p className="text-sm font-medium text-gray-200 mt-1">{health?.db_records || 0}</p>
            </div>
            <div className="bg-dark-700/50 rounded-lg p-3">
              <p className="text-xs text-gray-500">API Status</p>
              <p className="text-sm font-medium text-emerald-400 mt-1 flex items-center gap-1.5">
                <span className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
                Online
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button onClick={handleClearLogs} disabled={clearing} className="btn-danger flex items-center gap-2 text-sm">
              <Trash2 className="w-4 h-4" />
              {clearing ? 'Clearing...' : 'Clear All Logs'}
            </button>

            <div className="flex items-center gap-2">
              <select
                value={exportFormat}
                onChange={(e) => setExportFormat(e.target.value)}
                className="input-field py-2 px-3 text-sm w-24"
              >
                <option value="json">JSON</option>
                <option value="csv">CSV</option>
              </select>
              <button onClick={handleExport} className="btn-secondary flex items-center gap-2 text-sm">
                <Download className="w-4 h-4" />
                Export Report
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Retrain Confirmation Modal */}
      {showRetrainModal && (
        <Modal
          title={`Train on ${DATASET_INFO[selectedTrainDataset]?.name || selectedTrainDataset}`}
          message={`This will train the GRU+RF hybrid model on the ${DATASET_INFO[selectedTrainDataset]?.name} dataset. For large datasets (SWaT, X-IIoTID), a sample of 50,000 rows will be used. This may take a few minutes.`}
          confirmText="Start Training"
          onConfirm={() => handleRetrain(selectedTrainDataset)}
          onCancel={() => setShowRetrainModal(false)}
          type="warning"
        />
      )}

      {/* Reset Confirmation Modal */}
      {showResetModal && (
        <Modal
          title="Reset Blockchain"
          message="This will permanently delete all blockchain records and reinitialize with a genesis block. This action cannot be undone!"
          confirmText="Reset Blockchain"
          onConfirm={handleResetChain}
          onCancel={() => setShowResetModal(false)}
          type="danger"
        />
      )}
    </div>
  )
}

function Modal({ title, message, confirmText, onConfirm, onCancel, type = 'warning' }) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4"
      onClick={onCancel}>
      <div className="glass-card p-6 w-full max-w-md border border-dark-600 animate-fade-in"
        onClick={e => e.stopPropagation()}>
        <div className="flex items-center gap-3 mb-4">
          <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
            type === 'danger' ? 'bg-red-500/20' : 'bg-yellow-500/20'
          }`}>
            <AlertTriangle className={`w-5 h-5 ${type === 'danger' ? 'text-red-400' : 'text-yellow-400'}`} />
          </div>
          <h3 className="text-lg font-semibold text-gray-100">{title}</h3>
        </div>
        <p className="text-sm text-gray-400 mb-6">{message}</p>
        <div className="flex items-center gap-3 justify-end">
          <button onClick={onCancel} className="btn-secondary text-sm">Cancel</button>
          <button onClick={onConfirm}
            className={`font-semibold text-sm px-5 py-2.5 rounded-lg transition-all ${
              type === 'danger'
                ? 'bg-red-500 text-white hover:bg-red-600'
                : 'btn-primary'
            }`}>
            {confirmText}
          </button>
        </div>
      </div>
    </div>
  )
}
