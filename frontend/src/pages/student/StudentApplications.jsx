import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ClipboardList, CheckCircle2, Clock, XCircle } from 'lucide-react'
import api, { extractErrorMessage } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import { EmptyState, LoadingState, PageHeader, StatusBadge } from '../../components/UI'

export default function StudentApplications() {
  const toast = useToast()
  const [apps, setApps] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/applications')
      .then((res) => setApps(res.data.applications || []))
      .catch((err) => toast.error(extractErrorMessage(err)))
      .finally(() => setLoading(false))
  }, [toast])

  if (loading) return <LoadingState label="Loading application history..." />

  return (
    <div className="space-y-6">
      <PageHeader
        title="My Applications & Interview Rounds"
        subtitle="Track every placement application, recruitment round outcome, and offer status in real time."
      />

      {apps.length === 0 ? (
        <EmptyState
          icon={ClipboardList}
          title="No applications submitted yet"
          description="Explore available placement drives to check your eligibility and apply."
          action={
            <Link to="/student/drives" className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium">
              Browse Placement Drives
            </Link>
          }
        />
      ) : (
        <div className="space-y-4">
          {apps.map((a) => (
            <div key={a.id} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-indigo-600">{a.company_name}</p>
                  <h3 className="text-base font-bold text-slate-900">{a.job_title}</h3>
                  <p className="text-xs text-slate-500 mt-0.5">
                    {a.location} · Package: <strong className="font-mono text-slate-700">{a.offered_package_lpa || a.package_lpa} LPA</strong> · Applied {new Date(a.applied_at).toLocaleDateString()}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  {a.match_score != null && (
                    <span className="text-xs font-mono text-slate-600 bg-slate-100 px-2.5 py-1 rounded-full">
                      Match: {a.match_score}%
                    </span>
                  )}
                  <StatusBadge status={a.status} />
                </div>
              </div>

              {a.remarks && (
                <p className="mt-3 text-xs text-slate-600 bg-slate-50 rounded-xl px-3.5 py-2 border border-slate-200/70">
                  <strong>Officer Remarks:</strong> {a.remarks}
                </p>
              )}

              <div className="mt-4">
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2.5">Recruitment Rounds</p>
                {(!a.rounds || a.rounds.length === 0) ? (
                  <p className="text-xs text-slate-500">Screening round pending scheduling.</p>
                ) : (
                  <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
                    {a.rounds.map((r) => (
                      <div key={r.id} className="p-3 rounded-xl border border-slate-200 bg-slate-50/70">
                        <div className="flex items-center justify-between gap-2">
                          <span className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
                            {r.status === 'passed' && <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />}
                            {r.status === 'failed' && <XCircle className="w-3.5 h-3.5 text-rose-600" />}
                            {!['passed', 'failed'].includes(r.status) && <Clock className="w-3.5 h-3.5 text-amber-500" />}
                            R{r.round_number}: {r.round_name}
                          </span>
                          <StatusBadge status={r.status} />
                        </div>
                        {r.scheduled_date && (
                          <p className="text-[11px] font-mono text-slate-500 mt-1.5">
                            {new Date(r.scheduled_date).toLocaleDateString()}
                          </p>
                        )}
                        {r.feedback && <p className="text-[11px] text-slate-600 mt-1">{r.feedback}</p>}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
