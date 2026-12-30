import { useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  LayoutDashboard,
  UserCircle,
  Briefcase,
  ClipboardList,
  Building2,
  Users,
  Sparkles,
  BarChart3,
  ShieldCheck,
  LogOut,
  Menu,
  X,
  Bell,
  GraduationCap,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function DashboardLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [notifOpen, setNotifOpen] = useState(false)

  const isOfficer = user?.role === 'officer'

  const primaryLinks = isOfficer
    ? [
        { to: '/officer', label: 'Officer Overview', icon: LayoutDashboard, end: true },
        { to: '/officer/companies', label: 'Companies', icon: Building2 },
        { to: '/officer/drives', label: 'Placement Drives', icon: Briefcase },
        { to: '/officer/students', label: 'Student Directory', icon: Users },
        { to: '/officer/applications', label: 'Applications', icon: ClipboardList },
      ]
    : [
        { to: '/student', label: 'My Dashboard', icon: LayoutDashboard, end: true },
        { to: '/student/profile', label: 'My Profile & Resume', icon: UserCircle },
        { to: '/student/drives', label: 'Placement Drives', icon: Briefcase },
        { to: '/student/applications', label: 'My Applications', icon: ClipboardList },
      ]

  const platformLinks = [
    { to: '/ai', label: 'AI Studio & Assistant', icon: Sparkles },
    { to: '/analytics', label: 'Analytics & BI', icon: BarChart3 },
    { to: '/qa', label: 'QA Testing Suite', icon: ShieldCheck },
  ]

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const navClass = ({ isActive }) =>
    `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
      isActive
        ? 'bg-indigo-600 text-white shadow-sm shadow-indigo-900/30'
        : 'text-slate-300 hover:bg-slate-800/80 hover:text-white'
    }`

  return (
    <div className="min-h-screen flex bg-slate-50">
      {/* Mobile backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-slate-900/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed lg:sticky top-0 left-0 z-40 h-screen w-64 bg-slate-950 text-white flex flex-col shrink-0 transition-transform duration-200 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        <div className="h-16 px-5 flex items-center justify-between border-b border-slate-800/80">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-sky-500 flex items-center justify-center shadow-sm">
              <GraduationCap className="w-5 h-5 text-white" />
            </div>
            <div>
              <p className="text-sm font-bold tracking-tight text-white leading-tight">PlaceMentor AI</p>
              <p className="text-[10px] text-slate-400 leading-tight">Placement Intelligence</p>
            </div>
          </Link>
          <button
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden text-slate-400 hover:text-white"
            aria-label="Close navigation"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-5 space-y-6">
          <div>
            <p className="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              {isOfficer ? 'Placement Cell' : 'Student Portal'}
            </p>
            <div className="space-y-1">
              {primaryLinks.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  onClick={() => setSidebarOpen(false)}
                  className={navClass}
                >
                  <item.icon className="w-4 h-4 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </div>
          </div>

          <div>
            <p className="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              AI, Analytics & QA
            </p>
            <div className="space-y-1">
              {platformLinks.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={() => setSidebarOpen(false)}
                  className={navClass}
                >
                  <item.icon className="w-4 h-4 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </div>
          </div>
        </nav>

        <div className="p-3 border-t border-slate-800/80">
          <div className="flex items-center gap-3 px-2.5 py-2 rounded-xl bg-slate-900/90 mb-2">
            <div className="w-8 h-8 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 flex items-center justify-center text-xs font-bold shrink-0">
              {(user?.full_name || 'U').slice(0, 1).toUpperCase()}
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-xs font-semibold text-white truncate">{user?.full_name}</p>
              <p className="text-[11px] text-slate-400 capitalize truncate">{user?.role}</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl text-xs font-medium text-slate-300 hover:bg-rose-500/15 hover:text-rose-300 transition-colors"
          >
            <LogOut className="w-4 h-4" />
            <span>Sign out</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-20 h-16 bg-white/90 backdrop-blur-md border-b border-slate-200/80 px-4 sm:px-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
              aria-label="Open menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="hidden sm:flex items-center gap-2 text-xs text-slate-500 bg-slate-100 px-3 py-1.5 rounded-full">
              <span className="w-2 h-2 rounded-full bg-emerald-500" />
              <span>Demo dataset active · Real-time database queries</span>
            </div>
          </div>

          <div className="flex items-center gap-3 relative">
            <span className="px-2.5 py-1 rounded-full text-xs font-semibold capitalize bg-indigo-50 text-indigo-700 border border-indigo-200">
              {isOfficer ? 'Placement Officer' : 'Student'}
            </span>
            <button
              onClick={() => setNotifOpen((v) => !v)}
              className="p-2 rounded-xl text-slate-500 hover:bg-slate-100 hover:text-slate-800 relative"
              aria-label="Notifications"
            >
              <Bell className="w-4.5 h-4.5" />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-indigo-600" />
            </button>
            {notifOpen && (
              <div className="absolute right-0 top-12 w-72 bg-white rounded-2xl border border-slate-200 shadow-xl p-3 z-30">
                <p className="text-xs font-semibold text-slate-800 px-2 pb-2 border-b border-slate-100">
                  Platform Notices
                </p>
                <div className="py-2 space-y-2 text-xs text-slate-600">
                  <div className="p-2 rounded-lg bg-slate-50">
                    All KPIs, eligibility badges, and AI recommendations are computed live from database records.
                  </div>
                  <div className="p-2 rounded-lg bg-amber-50 text-amber-800">
                    Synthetic demo data is labeled clearly for academic/portfolio demonstration.
                  </div>
                </div>
              </div>
            )}
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
