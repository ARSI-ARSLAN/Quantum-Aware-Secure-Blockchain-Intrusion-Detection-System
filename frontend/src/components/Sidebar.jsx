import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import {
  LayoutDashboard,
  Radio,
  Link2,
  BarChart3,
  Gamepad2,
  Settings,
  Shield,
  LogOut,
  User
} from 'lucide-react'

const navItems = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/monitor', label: 'Live Monitor', icon: Radio },
  { path: '/logs', label: 'Chain Logs', icon: Link2 },
  { path: '/analytics', label: 'Analytics', icon: BarChart3 },
  { path: '/simulate', label: 'Simulate', icon: Gamepad2 },
  { path: '/settings', label: 'Settings', icon: Settings },
]

export default function Sidebar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <aside className="w-[240px] h-screen bg-dark-800 border-r border-dark-700 flex flex-col flex-shrink-0">
      {/* Logo */}
      <div className="p-5 border-b border-dark-700">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-neon-green/10 rounded-xl flex items-center justify-center">
            <Shield className="w-6 h-6 text-neon-green" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-gray-100 tracking-tight">QASB-IDS</h1>
            <p className="text-[10px] text-gray-500 uppercase tracking-widest">Quantum Security</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-4 px-3 space-y-1 overflow-y-auto">
        {navItems.map(({ path, label, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            end={path === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 group ${
                isActive
                  ? 'bg-neon-green/10 text-neon-green border border-neon-green/20'
                  : 'text-gray-400 hover:text-gray-200 hover:bg-dark-700'
              }`
            }
          >
            <Icon className="w-[18px] h-[18px] flex-shrink-0" />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      {/* System Status */}
      <div className="px-3 py-3 border-t border-dark-700">
        <div className="flex items-center gap-2 px-3 py-2 text-xs text-gray-500">
          <span className="w-2 h-2 bg-neon-green rounded-full animate-pulse" />
          <span>System Operational</span>
        </div>
      </div>

      {/* User section */}
      <div className="p-3 border-t border-dark-700">
        <div className="flex items-center justify-between px-3 py-2">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-neon-blue/20 rounded-lg flex items-center justify-center">
              <User className="w-4 h-4 text-neon-blue" />
            </div>
            <div>
              <p className="text-sm font-medium text-gray-300">{user?.username || 'Admin'}</p>
              <p className="text-[10px] text-gray-500">Administrator</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="p-2 text-gray-500 hover:text-accent-danger hover:bg-accent-danger/10 rounded-lg transition-all"
            title="Logout"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>
    </aside>
  )
}
