import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Users,
  Award,
  TrendingUp,
  Building2,
  Briefcase,
  IndianRupee,
  Download,
  ArrowRight,
} from 'lucide-react'
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts'
import api, { downloadAuthenticatedCsv, extractErrorMessage } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import { LoadingState, PageHeader, StatCard, StatusBadge } from '../../components/UI'

export default function OfficerDashboard() {
  const toast = useToast()
  const [analytics, setAnalytics] = useState(null)
  const [recentApps, setRecentApps] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const load = async () => {
      try {
        const [aRes, appRes] = await Promise.all([
          api.get('/analytics/overview'),
          api.get('/applications'),
        ])
        setAnalytics(aRes.data)
        setRecentApps((appRes.data.applications || []).slice(0, 6))
      } catch (err) {
        toast.error(extractErrorMessage(err))
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [toast])

  const handleExport = async () => {
    try {
      await downloadAuthenticatedCsv('/analytics/export/csv?report_type=students', 'placementor_students.csv')
      toast.success('Student placement report CSV downloaded!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  if (loading) return <LoadingState label="Loading placement cell overview..." />
  if (!analytics) return null

  const { overview, branch_analytics, conversion_funnel } = analytics

  return (
    <div className="space-y-6">
      <PageHeader
        title="Placement Officer Dashboard"
        subtitle="Live operational overview calculated directly from database records (synthetic demo cohort)."
        actions={
          <>
            <button
              onClick={handleExport}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl border border-slate-300 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              <Download className="w-4 h-4" /> Export CSV
            </button>
            <Link
              to="/officer/drives"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
            >
              <Briefcase className="w-4 h-4" /> Manage Drives
            </Link>
          </>
        }
      />

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Students" value={overview.total_students} subtitle={`${overview.unplaced_students} unplaced · ${overview.in_process_students} in process`} icon={Users} accent="indigo" />
        <StatCard label="Placed Students" value={overview.placed_students} subtitle={`${overview.placement_percentage}% placement rate`} icon={Award} accent="emerald" />
        <StatCard label="Average Package" value={`${overview.average_package_lpa} LPA`} subtitle={`Highest: ${overview.highest_package_lpa} LPA`} icon={IndianRupee} accent="sky" />
        <StatCard label="Active Drives" value={overview.active_drives} subtitle={`${overview.total_companies} partner companies`} icon={Building2} accent="amber" />
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-semibold text-slate-900">Branch-wise Placement Rate (%)</h2>
              <p className="text-xs text-slate-500">Compare placement outcomes across engineering departments</p>
            </div>
            <Link to="/analytics" className="text-xs font-medium text-indigo-600 hover:underline inline-flex items-center gap-1">
              Full BI <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={branch_analytics} margin={{ top: 8, right: 10, left: -16, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="branch" tick={{ fontSize: 12, fill: '#475569' }} axisLine={false} tickLine={false} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12, fill: '#64748b' }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ borderRadius: 12, borderColor: '#e2e8f0', fontSize: 12 }} />
                <Bar dataKey="placement_rate" name="Placement %" fill="#4f46e5" radius={[8, 8, 0, 0]} maxBarSize={46} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <h2 className="text-base font-semibold text-slate-900 flex items-center gap-2 mb-4">
            <TrendingUp className="w-4.5 h-4.5 text-indigo-600" /> Conversion Funnel
          </h2>
          <div className="space-y-4">
            {conversion_funnel.map((stage, idx) => (
              <div key={stage.stage}>
                <div className="flex justify-between text-xs mb-1.5">
                  <span className="font-medium text-slate-700">{stage.stage}</span>
                  <span className="font-mono text-slate-600">
                    {stage.count} ({stage.rate_pct}%)
                  </span>
                </div>
                <div className="h-3 rounded-full bg-slate-100 overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all duration-500"
                    style={{
                      width: `${Math.max(4, stage.rate_pct)}%`,
                      backgroundColor: ['#4f46e5', '#0284c7', '#d97706', '#059669'][idx] || '#4f46e5',
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-base font-semibold text-slate-900">Recent Student Applications</h2>
          <Link to="/officer/applications" className="text-xs font-medium text-indigo-600 hover:underline">
            Manage all &rarr;
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 text-xs uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-5 py-3">Student</th>
                <th className="px-5 py-3">Branch</th>
                <th className="px-5 py-3">Company & Role</th>
                <th className="px-5 py-3">Match</th>
                <th className="px-5 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {recentApps.map((a) => (
                <tr key={a.id} className="hover:bg-slate-50/70">
                  <td className="px-5 py-3">
                    <p className="font-medium text-slate-900">{a.student_name}</p>
                    <p className="text-xs font-mono text-slate-500">{a.student_roll}</p>
                  </td>
                  <td className="px-5 py-3 text-slate-600">{a.student_branch} ({a.student_cgpa})</td>
                  <td className="px-5 py-3">
                    <p className="font-medium text-slate-800">{a.company_name}</p>
                    <p className="text-xs text-slate-500">{a.job_title}</p>
                  </td>
                  <td className="px-5 py-3 font-mono text-xs text-indigo-600">{a.match_score ?? '—'}%</td>
                  <td className="px-5 py-3"><StatusBadge status={a.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
