import { Loader2, Inbox } from 'lucide-react'

export function StatCard({ label, value, subtitle, icon: Icon, accent = 'indigo' }) {
  const accentMap = {
    indigo: 'bg-indigo-50 text-indigo-600 border-indigo-100',
    emerald: 'bg-emerald-50 text-emerald-600 border-emerald-100',
    amber: 'bg-amber-50 text-amber-600 border-amber-100',
    rose: 'bg-rose-50 text-rose-600 border-rose-100',
    sky: 'bg-sky-50 text-sky-600 border-sky-100',
    slate: 'bg-slate-100 text-slate-700 border-slate-200',
  }
  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs hover:shadow-sm transition-shadow">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
          <p className="mt-2 text-2xl font-bold tracking-tight text-slate-900 font-mono">{value}</p>
          {subtitle && <p className="mt-1 text-xs text-slate-500 truncate">{subtitle}</p>}
        </div>
        {Icon && (
          <div className={`p-2.5 rounded-xl border shrink-0 ${accentMap[accent] || accentMap.indigo}`}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
    </div>
  )
}

export function StatusBadge({ status }) {
  const s = (status || '').toLowerCase()
  const styles = {
    eligible: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    not_eligible: 'bg-rose-50 text-rose-700 border-rose-200',
    open: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    closed: 'bg-slate-100 text-slate-600 border-slate-200',
    completed: 'bg-sky-50 text-sky-700 border-sky-200',
    draft: 'bg-amber-50 text-amber-700 border-amber-200',
    placed: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    unplaced: 'bg-slate-100 text-slate-600 border-slate-200',
    in_process: 'bg-indigo-50 text-indigo-700 border-indigo-200',
    applied: 'bg-sky-50 text-sky-700 border-sky-200',
    shortlisted: 'bg-indigo-50 text-indigo-700 border-indigo-200',
    interviewing: 'bg-amber-50 text-amber-700 border-amber-200',
    offered: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    selected: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    rejected: 'bg-rose-50 text-rose-700 border-rose-200',
    withdrawn: 'bg-slate-100 text-slate-600 border-slate-200',
    scheduled: 'bg-sky-50 text-sky-700 border-sky-200',
    passed: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    pass: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    failed: 'bg-rose-50 text-rose-700 border-rose-200',
    fail: 'bg-rose-50 text-rose-700 border-rose-200',
    blocked: 'bg-amber-50 text-amber-700 border-amber-200',
    not_run: 'bg-slate-100 text-slate-600 border-slate-200',
    pending: 'bg-amber-50 text-amber-700 border-amber-200',
    critical: 'bg-rose-50 text-rose-700 border-rose-200',
    high: 'bg-amber-50 text-amber-700 border-amber-200',
    medium: 'bg-sky-50 text-sky-700 border-sky-200',
    low: 'bg-slate-100 text-slate-600 border-slate-200',
  }
  const label = (status || 'unknown').replace(/_/g, ' ')
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium capitalize border whitespace-nowrap ${
        styles[s] || 'bg-slate-100 text-slate-700 border-slate-200'
      }`}
    >
      {label}
    </span>
  )
}

export function LoadingState({ label = 'Loading data...' }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-slate-500 gap-3">
      <Loader2 className="w-7 h-7 animate-spin text-indigo-600" />
      <p className="text-sm font-medium">{label}</p>
    </div>
  )
}

export function EmptyState({ icon: Icon = Inbox, title = 'No records found', description, action }) {
  return (
    <div className="flex flex-col items-center justify-center py-14 px-6 text-center bg-white rounded-2xl border border-dashed border-slate-300">
      <div className="w-12 h-12 rounded-2xl bg-slate-100 flex items-center justify-center text-slate-400 mb-3">
        <Icon className="w-6 h-6" />
      </div>
      <h3 className="text-sm font-semibold text-slate-800">{title}</h3>
      {description && <p className="mt-1 text-xs text-slate-500 max-w-md">{description}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  )
}

export function Modal({ open, onClose, title, subtitle, children, size = 'lg' }) {
  if (!open) return null
  const widths = {
    sm: 'max-w-md',
    md: 'max-w-xl',
    lg: 'max-w-2xl',
    xl: 'max-w-4xl',
  }
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-xs">
      <div className={`bg-white rounded-2xl shadow-2xl w-full ${widths[size] || widths.lg} max-h-[90vh] flex flex-col border border-slate-200`}>
        <div className="flex items-start justify-between gap-4 px-6 py-4 border-b border-slate-200">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">{title}</h2>
            {subtitle && <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>}
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-700 text-xl leading-none px-1.5 py-0.5 rounded-lg hover:bg-slate-100"
            aria-label="Close modal"
          >
            &times;
          </button>
        </div>
        <div className="p-6 overflow-y-auto">{children}</div>
      </div>
    </div>
  )
}

export function PageHeader({ title, subtitle, actions }) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">{title}</h1>
        {subtitle && <p className="mt-1 text-sm text-slate-500">{subtitle}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2.5">{actions}</div>}
    </div>
  )
}
