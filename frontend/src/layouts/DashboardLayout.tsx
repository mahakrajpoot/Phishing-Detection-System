
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  ShieldCheck,
  LayoutDashboard,
  ScanSearch,
  Radar,
  Globe,
  History,
  FileChartColumn,
  ChartNoAxesCombined,
  Settings,
  LogOut,
  Menu,
  X,
} from 'lucide-react'
import { useState } from 'react'
import CyberBackground from '../components/CyberBackground'

const navigation = [
  { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { name: 'URL Scanner', path: '/dashboard/scanner', icon: ScanSearch },
  { name: 'Threat Analysis', path: '/dashboard/threats', icon: Radar },
  { name: 'Domain Intelligence', path: '/dashboard/domains', icon: Globe },
  { name: 'Scan History', path: '/dashboard/history', icon: History },
  { name: 'Security Reports', path: '/dashboard/reports', icon: FileChartColumn },
  { name: 'Model Performance', path: '/dashboard/model', icon: ChartNoAxesCombined },
]

export default function DashboardLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const navigate = useNavigate()

  return (
    <div className="dashboard-layout">
      <CyberBackground />

      <aside className={`dashboard-sidebar ${sidebarOpen ? 'sidebar-open' : ''}`}>
        <div className="sidebar-brand">
          <ShieldCheck size={26} />
          <span>PhishGuard <b>AI</b></span>
          <button
            className="mobile-close"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close menu"
          >
            <X size={19} />
          </button>
        </div>

        <div className="sidebar-section-label">WORKSPACE</div>

        <nav className="sidebar-nav">
          {navigation.map((item) => {
            const Icon = item.icon

            return (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === '/dashboard'}
                className={({ isActive }) =>
                  `sidebar-link ${isActive ? 'active' : ''}`
                }
                onClick={() => setSidebarOpen(false)}
              >
                <Icon size={18} />
                <span>{item.name}</span>
              </NavLink>
            )
          })}
        </nav>

        <div className="sidebar-bottom">
          <button className="sidebar-link" onClick={() => navigate('/dashboard/settings')}>
            <Settings size={18} />
            <span>Settings</span>
          </button>

          <button className="sidebar-link logout-link" onClick={() => navigate('/')}>
            <LogOut size={18} />
            <span>Back to Home</span>
          </button>

          <div className="sidebar-version">
            <span className="status-dot" />
            PhishGuard AI · ML Security
          </div>
        </div>
      </aside>

      {sidebarOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <div className="dashboard-main">
        <header className="dashboard-topbar">
          <button
            className="mobile-menu"
            onClick={() => setSidebarOpen(true)}
            aria-label="Open menu"
          >
            <Menu size={21} />
          </button>

          <div className="topbar-status">
            <span className="status-dot" />
            Detection Engine Ready
          </div>

          <div className="topbar-user">
            <div className="user-avatar">U</div>
            <span>Workspace User</span>
          </div>
        </header>

        <div className="dashboard-page-content">
          <Outlet />
        </div>
      </div>
    </div>
  )
}
