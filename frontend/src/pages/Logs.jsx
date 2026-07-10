import { useState, useEffect } from 'react'
import api from '../api/axios'
import AlertBadge from '../components/AlertBadge'
import LoadingSpinner from '../components/LoadingSpinner'
import { Link2, CheckCircle2, AlertTriangle, Download, Eye, X, ChevronLeft, ChevronRight, ShieldCheck } from 'lucide-react'
import toast from 'react-hot-toast'

export default function Logs() {
  const [logs, setLogs] = useState([])
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [selectedBlock, setSelectedBlock] = useState(null)
  const [verifying, setVerifying] = useState(false)
  const [chainValid, setChainValid] = useState(null)

  const fetchLogs = async (p = 1) => {
    setLoading(true)
    try {
      const res = await api.get(`/logs?page=${p}&limit=15`)
      setLogs(res.data.logs)
      setTotalPages(res.data.total_pages)
      setTotal(res.data.total)
    } catch (err) {
      toast.error('Failed to load chain logs')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchLogs(page)
  }, [page])

  const verifyChain = async () => {
    setVerifying(true)
    try {
      const res = await api.get('/health')
      setChainValid(res.data.blockchain_valid)
      toast.success(res.data.blockchain_valid ? 'Chain integrity verified!' : 'Chain tampering detected!')
    } catch {
      toast.error('Verification failed')
    } finally {
      setVerifying(false)
    }
  }

  const exportCSV = async () => {
    try {
      const res = await api.post('/export', { format: 'csv' }, { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data]))
      const link = document.createElement('a')
      link.href = url
      link.download = 'qasb_ids_logs.csv'
      link.click()
      window.URL.revokeObjectURL(url)
      toast.success('Logs exported successfully')
    } catch {
      toast.error('Export failed')
    }
  }

  return (
    <div className="space-y-4 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h1 className="page-title flex items-center gap-2">
            <Link2 className="w-6 h-6 text-neon-green" />
            Tamper-Proof Alert Ledger
          </h1>
          <p className="page-subtitle">Blockchain-secured intrusion detection records</p>
        </div>
        <div className="flex items-center gap-3">
          {/* Chain validity badge */}
          {chainValid !== null && (
            <div className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium ${
              chainValid
                ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                : 'bg-red-500/10 text-red-400 border border-red-500/20'
            }`}>
              {chainValid ? <CheckCircle2 className="w-3.5 h-3.5" /> : <AlertTriangle className="w-3.5 h-3.5" />}
              {chainValid ? 'Chain Valid' : 'Tampering Detected'}
            </div>
          )}
          <button onClick={verifyChain} disabled={verifying} className="btn-secondary flex items-center gap-2 text-xs py-2">
            <ShieldCheck className="w-4 h-4" />
            {verifying ? 'Verifying...' : 'Verify Chain'}
          </button>
          <button onClick={exportCSV} className="btn-secondary flex items-center gap-2 text-xs py-2">
            <Download className="w-4 h-4" />
            Export CSV
          </button>
        </div>
      </div>

      {/* Table */}
      <div className="glass-card overflow-hidden">
        {loading ? (
          <LoadingSpinner text="Loading blockchain records..." />
        ) : logs.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-gray-500">
            <Link2 className="w-12 h-12 mb-3 opacity-30" />
            <p className="text-sm">No blockchain records yet</p>
            <p className="text-xs mt-1">Run attack simulations to populate the ledger</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-dark-700/50 text-xs text-gray-500 uppercase tracking-wider">
                  <th className="text-left px-4 py-3 font-medium">Block #</th>
                  <th className="text-left px-4 py-3 font-medium">Timestamp</th>
                  <th className="text-left px-4 py-3 font-medium">Device</th>
                  <th className="text-left px-4 py-3 font-medium">Attack Type</th>
                  <th className="text-left px-4 py-3 font-medium">Confidence</th>
                  <th className="text-left px-4 py-3 font-medium">Hash</th>
                  <th className="text-center px-4 py-3 font-medium">Valid</th>
                  <th className="text-center px-4 py-3 font-medium">Details</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.index} className="table-row">
                    <td className="px-4 py-3 font-mono text-neon-green font-semibold">#{log.index}</td>
                    <td className="px-4 py-3 text-xs text-gray-400 font-mono">
                      {new Date(log.timestamp).toLocaleString()}
                    </td>
                    <td className="px-4 py-3 text-gray-300">{log.device_id}</td>
                    <td className="px-4 py-3"><AlertBadge type={log.attack_type} /></td>
                    <td className="px-4 py-3 font-mono text-gray-300">
                      {(log.confidence * 100).toFixed(1)}%
                    </td>
                    <td className="px-4 py-3">
                      <span className="font-mono text-xs text-gray-500 bg-dark-700 px-2 py-1 rounded cursor-pointer hover:text-gray-300"
                        title={log.hash}>
                        {log.hash.slice(0, 6)}...{log.hash.slice(-4)}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-center">
                      {log.is_valid ? (
                        <CheckCircle2 className="w-4 h-4 text-emerald-400 mx-auto" />
                      ) : (
                        <AlertTriangle className="w-4 h-4 text-red-400 mx-auto" />
                      )}
                    </td>
                    <td className="px-4 py-3 text-center">
                      <button
                        onClick={() => setSelectedBlock(log)}
                        className="p-1.5 hover:bg-dark-700 rounded-lg transition-colors text-gray-500 hover:text-gray-300"
                      >
                        <Eye className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between px-1">
          <p className="text-xs text-gray-500">{total} total records</p>
          <div className="flex items-center gap-2">
            <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}
              className="btn-secondary py-1.5 px-3 text-xs disabled:opacity-30">
              <ChevronLeft className="w-4 h-4" />
            </button>
            <span className="text-xs text-gray-400">Page {page} of {totalPages}</span>
            <button onClick={() => setPage(p => Math.min(totalPages, p + 1))} disabled={page === totalPages}
              className="btn-secondary py-1.5 px-3 text-xs disabled:opacity-30">
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      {/* Block Detail Modal */}
      {selectedBlock && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4"
          onClick={() => setSelectedBlock(null)}>
          <div className="glass-card p-6 w-full max-w-lg border border-dark-600 animate-fade-in"
            onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-100">Block #{selectedBlock.index}</h3>
              <button onClick={() => setSelectedBlock(null)}
                className="p-1 hover:bg-dark-700 rounded-lg text-gray-500">
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="space-y-3 text-sm">
              <DetailRow label="Timestamp" value={selectedBlock.timestamp} />
              <DetailRow label="Device ID" value={selectedBlock.device_id} />
              <DetailRow label="Attack Type" value={selectedBlock.attack_type} />
              <DetailRow label="Confidence" value={`${(selectedBlock.confidence * 100).toFixed(2)}%`} />
              <DetailRow label="Hash" value={selectedBlock.hash} mono />
              <DetailRow label="Previous Hash" value={selectedBlock.previous_hash} mono />
              <DetailRow label="Valid" value={selectedBlock.is_valid ? '✅ Yes' : '❌ No'} />
              {selectedBlock.data && (
                <div>
                  <span className="text-gray-500 text-xs">Packet Data</span>
                  <pre className="mt-1 p-3 bg-dark-900 rounded-lg text-xs font-mono text-gray-400 overflow-x-auto">
                    {JSON.stringify(selectedBlock.data, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function DetailRow({ label, value, mono }) {
  return (
    <div className="flex flex-col gap-0.5">
      <span className="text-xs text-gray-500">{label}</span>
      <span className={`text-gray-200 ${mono ? 'font-mono text-xs break-all' : ''}`}>{value}</span>
    </div>
  )
}
