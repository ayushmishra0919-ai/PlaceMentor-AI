import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Briefcase,
  CheckCircle2,
  ClipboardList,
  Award,
  Sparkles,
  FileText,
  ArrowRight,
  CalendarClock,
  Target,
} from 'lucide-react'
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts'
import api, { extractErrorMessage } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import { LoadingState, PageHeader, StatCard, StatusBadge, EmptyState } from '../../components/UI'

export default function StudentDashboard() {
  const toast = useToast()
  const [data, setData] = useState(null)
  const [recs, setRecs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const load = async () => {
      try {
        const [dashRes, recRes] = await Promise.all([
          api.get('/students/me/dashboard-summary'),
          api.get('/ai/recommendations'),
        ])
        setData(dashRes.data)
        setRecs((recRes.data.recommendations || []).slice(0, 4))
      } catch (err) {
        toast.error(extractErrorMessage(err, 'Failed to load dashboard'))
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [toast])

  if (loading) return <LoadingState label="Loading your placement progress..." />
  if (!data) return <EmptyState title="Unable to load dashboard" />

  const { student, stats, upcoming_rounds, recent_applications } = data

  const readinessChartData = [
    { name: 'Skills', value: Math.min(100, (stats.skills_count || 0) * 10) },
    { name: 'Projects', value: Math.min(100, (stats.projects_count || 0) * 33) },
    { name: 'Certs', value: Math.min(100, (stats.certifications_count || 0) * 33) },
    { name: 'Resume', value: stats.resume_score || 0 },
    { name: 'CGPA', value: Math.round((student.cgpa || 0) * 10) },
  ]

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Welcome, ${student.full_name?.split(' ')[0] || 'Student'}`}
        subtitle={`${student.roll_number} · ${student.branch} · Class of ${student.graduation_year} · CGPA ${student.cgpa.toFixed(2)}`}
        actions={
          <>
            <Link
              to="/student/profile"
              className="px-4 py-2 rounded-xl border border-slate-300 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Edit Profile & Resume
            </Link>
            <Link
              to="/ai"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
            >
              <Sparkles className="w-4 h-4" /> Open AI Studio
            </Link>
          </>
        }
      />

      {/* KPI Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          label="Eligible Drives"
          value={stats.eligible_drives}
          subtitle={`of ${stats.open_drives} open drives`}
          icon={CheckCircle2}
          accent="emerald"
        />
        <StatCard
          label="Applications"
          value={stats.applications_count}
          subtitle={`${stats.shortlisted_count} shortlisted`}
          icon={ClipboardList}
          accent="indigo"
        />
        <StatCard
          label="Selected / Offered"
          value={stats.selected_count}
          subtitle={`Status: ${student.placement_status.replace('_', ' ')}`}
          icon={Award}
          accent="sky"
        />
        <StatCard
          label="Resume Score"
          value={stats.resume_score != null ? `${stats.resume_score}/100` : '—'}
          subtitle={`${stats.skills_count} skills · ${stats.projects_count} projects`}
          icon={FileText}
          accent="amber"
        />
      </div>

      {/* Main Grid */}
      <div className="grid lg:grid-cols-12 gap-6">
        {/* Profile Strength Chart */}
        <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-semibold text-slate-900">Profile Readiness Snapshot</h2>
              <p className="text-xs text-slate-500">Calculated dynamically from your live academic & portfolio records</p>
            </div>
            <Link to="/student/profile" className="text-xs font-medium text-indigo-600 hover:underline">
              Improve &rarr;
            </Link>
          </div>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={readinessChartData} margin={{ top: 8, right: 10, left: -16, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 12, fill: '#475569' }} axisLine={false} tickLine={false} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12, fill: '#64748b' }} axisLine={false} tickLine={false} />
                <Tooltip
                  formatter={(v) => [`${v}%`, 'Score']}
                  contentStyle={{ borderRadius: 12, borderColor: '#e2e8f0', fontSize: 12 }}
                />
                <Bar dataKey="value" fill="#4f46e5" radius={[8, 8, 0, 0]} maxBarSize={48} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Upcoming Interview Rounds */}
        <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900 flex items-center gap-2">
              <CalendarClock className="w-4.5 h-4.5 text-indigo-600" /> Upcoming Rounds
            </h2>
            <Link to="/student/applications" className="text-xs font-medium text-indigo-600 hover:underline">
              View all
            </Link>
          </div>
          {upcoming_rounds.length === 0 ? (
            <div className="flex-1 flex flex-col items-center justify-center text-center py-8 text-slate-400">
              <Briefcase className="w-8 h-8 mb-2 opacity-60" />
              <p className="text-sm font-medium text-slate-600">No scheduled rounds yet</p>
              <p className="text-xs mt-1">Apply to eligible placement drives to begin interviewing.</p>
            </div>
          ) : (
            <div className="space-y-3">
              {upcoming_rounds.map((r) => (
                <div key={r.id} className="p-3.5 rounded-xl bg-slate-50 border border-slate-200/80 flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-slate-900 truncate">{r.round_name}</p>
                    <p className="text-xs text-slate-600 truncate">{r.company_name} · {r.job_title}</p>
                    {r.scheduled_date && (
                      <p className="text-[11px] font-mono text-slate-500 mt-1">
                        {new Date(r.scheduled_date).toLocaleDateString()}
                      </p>
                    )}
                  </div>
                  <StatusBadge status={r.status} />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Bottom Grid: AI Recommendations + Recent Applications */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-6 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-semibold text-slate-900 flex items-center gap-2">
                <Target className="w-4.5 h-4.5 text-indigo-600" /> Top TF-IDF Job Matches
              </h2>
              <p className="text-[11px] text-slate-500">Similarity score measures skill/text overlap, not selection probability</p>
            </div>
            <Link to="/ai" className="text-xs font-medium text-indigo-600 hover:underline inline-flex items-center gap-1">
              Explore <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          {recs.length === 0 ? (
            <EmptyState title="No open drives available" />
          ) : (
            <div className="space-y-3">
              {recs.map((rec) => (
                <div key={rec.drive_id} className="p-3.5 rounded-xl border border-slate-200 hover:border-indigo-200 transition-colors">
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-sm font-semibold text-slate-900 truncate">{rec.job_title}</p>
                      <p className="text-xs text-slate-500 truncate">{rec.company_name} · {rec.package_lpa} LPA</p>
                    </div>
                    <div className="text-right shrink-0">
                      <span className="text-sm font-bold font-mono text-indigo-600">{rec.similarity_score}%</span>
                      <div className="mt-0.5"><StatusBadge status={rec.eligibility_status} /></div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="lg:col-span-6 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900">Recent Applications</h2>
            <Link to="/student/applications" className="text-xs font-medium text-indigo-600 hover:underline">
              View all &rarr;
            </Link>
          </div>
          {recent_applications.length === 0 ? (
            <EmptyState
              title="No applications yet"
              description="Browse eligible drives and apply in one click."
              action={
                <Link to="/student/drives" className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-xs font-semibold">
                  Browse Drives
                </Link>
              }
            />
          ) : (
            <div className="divide-y divide-slate-100">
              {recent_applications.map((a) => (
                <div key={a.id} className="py-3 flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-slate-900 truncate">{a.job_title}</p>
                    <p className="text-xs text-slate-500 truncate">
                      {a.company_name} · Applied {new Date(a.applied_at).toLocaleDateString()}
                    </p>
                  </div>
                  <StatusBadge status={a.status} />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
