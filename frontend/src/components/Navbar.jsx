import { useLocation } from 'react-router-dom'
import { Bell, Search, Shield } from 'lucide-react'
import { useState, useEffect } from 'react'

const pageTitles = {
  '/': 'Dashboard',
  '/monitor': 'Live Monitor',
  '/logs': 'Chain Logs',
  '/analytics': 'Analytics',
  '/simulate': 'Simulate Attack',
  '/settings': 'Settings',
}

export default function Navbar() {
  const location = useLocation()
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const interval = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(interval)
  }, [])

  const title = pageTitles[location.pathname] || 'QASB-IDS'

  return (
    <header className="h-16 bg-dark-800 border-b border-dark-700 flex items-center justify-between px-6 flex-shrink-0">
      <div className="flex items-center gap-4">
        <h2 className="text-lg font-semibold text-gray-100">{title}</h2>
        <div className="hidden md:flex items-center gap-2 px-3 py-1.5 bg-neon-green/10 rounded-full">
          <Shield className="w-3.5 h-3.5 text-neon-green" />
          <span className="text-xs font-medium text-neon-green">Protected</span>
        </div>
      </div>

      <div className="flex items-center gap-4">
        {/* Search */}
        <div className="hidden lg:flex items-center gap-2 bg-dark-700 rounded-lg px-3 py-2 border border-dark-600 w-64">
          <Search className="w-4 h-4 text-gray-500" />
          <input
            type="text"
            placeholder="Search events..."
            className="bg-transparent text-sm text-gray-300 placeholder-gray-500 focus:outline-none flex-1"
          />
        </div>

        {/* Clock */}
        <div className="text-xs text-gray-500 font-mono hidden md:block">
          {time.toLocaleTimeString()}
        </div>

        {/* Notifications */}
        <button className="relative p-2 text-gray-400 hover:text-gray-200 hover:bg-dark-700 rounded-lg transition-colors">
          <Bell className="w-5 h-5" />
          <span className="absolute top-1 right-1 w-2 h-2 bg-accent-danger rounded-full" />
        </button>
      </div>
    </header>
  )
}
