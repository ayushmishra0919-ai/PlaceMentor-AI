import { useEffect, useState } from 'react'
import { Download, Users, Award, IndianRupee, Building2, TrendingUp, Percent, Briefcase, Filter } from 'lucide-react'
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
  LineChart, Line, PieChart, Pie, Cell, Legend,
} from 'recharts'
import api, { downloadAuthenticatedCsv, extractErrorMessage } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import { LoadingState, PageHeader, StatCard } from '../components/UI'

const PIE_COLORS = ['#059669', '#e11d48']

export default function AnalyticsPage() {
  const { user } = useAuth()
  const toast = useToast()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({ academic_year: '', branch: '', company_id: '', placement_status: '' })

  const loadAnalytics = async () => {
    setLoading(true)
    try {
      const params = {}
      Object.entries(filters).forEach(([k, v]) => { if (v) params[k] = v })
      const res = await api.get('/analytics/overview', { params })
      setData(res.data)
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAnalytics()
  }, [filters])

  const handleExport = async (type) => {
    try {
      const q = new URLSearchParams({ report_type: type })
      Object.entries(filters).forEach(([k, v]) => { if (v) q.set(k, v) })
      await downloadAuthenticatedCsv(`/analytics/export/csv?${q.toString()}`, `placementor_${type}.csv`)
      toast.success(`Exported ${type} CSV report!`)
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  if (loading && !data) return <LoadingState label="Computing Pandas & NumPy analytics..." />
  if (!data) return null

  const { overview, branch_analytics, company_analytics, monthly_trends, cgpa_analysis, eligibility_summary, conversion_funnel, filter_options } = data

  const eligPie = [
    { name: 'Eligible Students', value: eligibility_summary.eligible_students },
    { name: 'Ineligible Students', value: eligibility_summary.ineligible_students },
  ]

  return (
    <div className="space-y-6">
      <PageHeader
        title="Placement Analytics & Business Intelligence"
        subtitle="Computed dynamically via SQLAlchemy, Pandas & NumPy from actual database records (synthetic demo dataset)."
        actions={
          user?.role === 'officer' && (
            <>
              <button onClick={() => handleExport('students')} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-300 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50">
                <Download className="w-3.5 h-3.5" /> Students CSV
              </button>
              <button onClick={() => handleExport('applications')} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-300 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50">
                <Download className="w-3.5 h-3.5" /> Applications CSV
              </button>
            </>
          )
        }
      />

      {/* Filters */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 flex flex-wrap items-center gap-3 shadow-xs">
        <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500">
          <Filter className="w-3.5 h-3.5" /> Filters:
        </span>
        <select value={filters.academic_year} onChange={(e) => setFilters({ ...filters, academic_year: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-1.5 text-xs bg-white">
          <option value="">All Academic Years</option>
          {filter_options.academic_years.map((y) => <option key={y} value={y}>{y}</option>)}
        </select>
        <select value={filters.branch} onChange={(e) => setFilters({ ...filters, branch: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-1.5 text-xs bg-white">
          <option value="">All Branches</option>
          {filter_options.branches.map((b) => <option key={b} value={b}>{b}</option>)}
        </select>
        <select value={filters.company_id} onChange={(e) => setFilters({ ...filters, company_id: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-1.5 text-xs bg-white">
          <option value="">All Companies</option>
          {filter_options.companies.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <select value={filters.placement_status} onChange={(e) => setFilters({ ...filters, placement_status: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-1.5 text-xs bg-white">
          <option value="">All Statuses</option>
          <option value="placed">Placed</option>
          <option value="in_process">In Process</option>
          <option value="unplaced">Unplaced</option>
        </select>
        {Object.values(filters).some(Boolean) && (
          <button onClick={() => setFilters({ academic_year: '', branch: '', company_id: '', placement_status: '' })} className="text-xs font-medium text-indigo-600 hover:underline">
            Reset
          </button>
        )}
      </div>

      {/* 8 KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Students" value={overview.total_students} icon={Users} accent="indigo" />
        <StatCard label="Placed Students" value={overview.placed_students} subtitle={`${overview.unplaced_students} unplaced`} icon={Award} accent="emerald" />
        <StatCard label="Placement Rate" value={`${overview.placement_percentage}%`} icon={Percent} accent="sky" />
        <StatCard label="Avg Package" value={`${overview.average_package_lpa} LPA`} subtitle={`Median: ${overview.median_package_lpa} LPA`} icon={IndianRupee} accent="amber" />
        <StatCard label="Highest Package" value={`${overview.highest_package_lpa} LPA`} icon={TrendingUp} accent="emerald" />
        <StatCard label="Total Companies" value={overview.total_companies} icon={Building2} accent="slate" />
        <StatCard label="Active Drives" value={overview.active_drives} subtitle={`of ${overview.total_drives} total`} icon={Briefcase} accent="indigo" />
        <StatCard label="App Conversion" value={`${overview.conversion_rate_pct}%`} subtitle={`${overview.total_applications} applications`} icon={TrendingUp} accent="rose" />
      </div>

      {/* Charts Grid */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Branch-wise Placement Overview</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={branch_analytics}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="branch" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12 }} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="placed_students" name="Placed" fill="#059669" radius={[6, 6, 0, 0]} />
                <Bar dataKey="unplaced_students" name="Unplaced / In Process" fill="#cbd5e1" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Monthly Application & Selection Trends</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={monthly_trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12 }} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Line type="monotone" dataKey="applications" name="Applications" stroke="#4f46e5" strokeWidth={2.5} dot={{ r: 3 }} />
                <Line type="monotone" dataKey="selected" name="Selected" stroke="#059669" strokeWidth={2.5} dot={{ r: 3 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">CGPA Band vs Placement Outcome</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={cgpa_analysis}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="cgpa_band" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12 }} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="placed" name="Placed" stackId="a" fill="#4f46e5" />
                <Bar dataKey="unplaced" name="Not Placed" stackId="a" fill="#e2e8f0" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Eligible vs Ineligible Students (Open Drives)</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={eligPie} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={58} outerRadius={88} paddingAngle={3}>
                  {eligPie.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Company Recruitment + Funnel */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-8 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Company-wise Recruitment Summary</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider">
                <tr>
                  <th className="px-4 py-2.5">Company</th>
                  <th className="px-4 py-2.5">Applications</th>
                  <th className="px-4 py-2.5">Shortlisted</th>
                  <th className="px-4 py-2.5">Selected</th>
                  <th className="px-4 py-2.5">Avg Pkg (LPA)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {company_analytics.map((c) => (
                  <tr key={c.company_name}>
                    <td className="px-4 py-2.5 font-semibold text-slate-900">{c.company_name}</td>
                    <td className="px-4 py-2.5 font-mono">{c.total_applications}</td>
                    <td className="px-4 py-2.5 font-mono">{c.shortlisted}</td>
                    <td className="px-4 py-2.5 font-mono text-emerald-700 font-semibold">{c.selected}</td>
                    <td className="px-4 py-2.5 font-mono">{c.avg_package_lpa || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="lg:col-span-4 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Application Conversion Rates</h2>
          <div className="space-y-3.5">
            {conversion_funnel.map((st, idx) => (
              <div key={st.stage}>
                <div className="flex justify-between text-xs mb-1">
                  <span className="font-medium text-slate-700">{st.stage}</span>
                  <span className="font-mono text-slate-600">{st.count} ({st.rate_pct}%)</span>
                </div>
                <div className="h-2.5 rounded-full bg-slate-100 overflow-hidden">
                  <div className="h-full rounded-full" style={{ width: `${Math.max(3, st.rate_pct)}%`, backgroundColor: ['#4f46e5', '#0284c7', '#d97706', '#059669'][idx] }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
