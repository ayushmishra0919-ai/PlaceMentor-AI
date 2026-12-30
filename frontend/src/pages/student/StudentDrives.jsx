import { useEffect, useState } from 'react'
import { Search, MapPin, Calendar, CheckCircle2, XCircle, Loader2, Briefcase } from 'lucide-react'
import api, { extractErrorMessage } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import { EmptyState, LoadingState, PageHeader, StatusBadge } from '../../components/UI'

export default function StudentDrives() {
  const toast = useToast()
  const [drives, setDrives] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [eligibleOnly, setEligibleOnly] = useState(false)
  const [applyingId, setApplyingId] = useState(null)

  const loadDrives = async () => {
    setLoading(true)
    try {
      const res = await api.get('/drives', {
        params: { status: 'open', search, eligible_only: eligibleOnly },
      })
      setDrives(res.data.drives || [])
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    const t = setTimeout(loadDrives, 200)
    return () => clearTimeout(t)
  }, [search, eligibleOnly])

  const handleApply = async (driveId) => {
    setApplyingId(driveId)
    try {
      await api.post('/applications', { drive_id: driveId })
      toast.success('Application submitted successfully!')
      loadDrives()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setApplyingId(null)
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Placement Drives"
        subtitle="Automatic eligibility is evaluated live against your CGPA, backlogs, branch, year, and required skills."
      />

      <div className="bg-white rounded-2xl border border-slate-200 p-4 flex flex-col sm:flex-row gap-3 items-stretch sm:items-center">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by role, company, location, or skill..."
            className="w-full rounded-xl border border-slate-300 pl-9 pr-3 py-2 text-sm outline-none focus:border-indigo-500"
          />
        </div>
        <label className="inline-flex items-center gap-2 text-sm text-slate-700 px-3 py-2 rounded-xl border border-slate-200 bg-slate-50 cursor-pointer shrink-0">
          <input
            type="checkbox"
            checked={eligibleOnly}
            onChange={(e) => setEligibleOnly(e.target.checked)}
            className="rounded accent-indigo-600"
          />
          <span>Eligible drives only</span>
        </label>
      </div>

      {loading ? (
        <LoadingState label="Evaluating eligibility across placement drives..." />
      ) : drives.length === 0 ? (
        <EmptyState icon={Briefcase} title="No matching placement drives" description="Try clearing your search or unchecking 'Eligible drives only'." />
      ) : (
        <div className="grid md:grid-cols-2 gap-5">
          {drives.map((d) => {
            const elig = d.eligibility || { eligible: false, reasons: [], missing_skills: [], matched_skills: [] }
            return (
              <div
                key={d.id}
                className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs hover:shadow-sm transition-shadow flex flex-col"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-xs font-semibold uppercase tracking-wide text-indigo-600">{d.company_name}</p>
                    <h3 className="text-base font-bold text-slate-900 mt-0.5">{d.job_title}</h3>
                    <div className="flex flex-wrap items-center gap-3 mt-1.5 text-xs text-slate-500">
                      <span className="inline-flex items-center gap-1"><MapPin className="w-3.5 h-3.5" /> {d.location}</span>
                      <span className="inline-flex items-center gap-1"><Calendar className="w-3.5 h-3.5" /> Due {d.application_deadline}</span>
                    </div>
                  </div>
                  <div className="text-right shrink-0">
                    <p className="text-lg font-bold font-mono text-slate-900">{d.package_lpa} <span className="text-xs font-normal text-slate-500">LPA</span></p>
                    <StatusBadge status={elig.status} />
                  </div>
                </div>

                <p className="mt-3 text-xs text-slate-600 leading-relaxed">{d.job_description}</p>

                <div className="mt-3 pt-3 border-t border-slate-100 grid grid-cols-3 gap-2 text-[11px] text-slate-600">
                  <div><span className="text-slate-400 block">Min CGPA</span><strong className="font-mono">{d.min_cgpa}</strong></div>
                  <div><span className="text-slate-400 block">Max Backlogs</span><strong className="font-mono">{d.max_backlogs}</strong></div>
                  <div><span className="text-slate-400 block">Branches</span><strong>{d.eligible_branches.join(', ')}</strong></div>
                </div>

                <div className="mt-3 flex flex-wrap gap-1.5">
                  {d.required_skills.map((sk) => {
                    const missing = (elig.missing_skills || []).includes(sk)
                    return (
                      <span
                        key={sk}
                        className={`px-2 py-0.5 rounded-full text-[11px] font-medium border ${
                          missing
                            ? 'bg-rose-50 text-rose-700 border-rose-200'
                            : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                        }`}
                      >
                        {sk}
                      </span>
                    )
                  })}
                </div>

                {!elig.eligible && elig.reasons?.length > 0 && (
                  <div className="mt-3 rounded-xl bg-rose-50 border border-rose-200/80 p-3 text-xs text-rose-800 space-y-1">
                    <p className="font-semibold flex items-center gap-1.5"><XCircle className="w-3.5 h-3.5" /> Reasons for ineligibility:</p>
                    <ul className="list-disc list-inside space-y-0.5 text-[11px]">
                      {elig.reasons.map((r, i) => <li key={i}>{r}</li>)}
                    </ul>
                  </div>
                )}

                <div className="mt-auto pt-4 flex items-center justify-between gap-3">
                  <span className="text-[11px] text-slate-500">
                    Skill match: <strong className="font-mono text-slate-700">{elig.skill_match_percentage ?? 0}%</strong>
                  </span>
                  {d.has_applied ? (
                    <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 px-3 py-1.5 rounded-xl capitalize">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Applied ({d.application_status})
                    </span>
                  ) : (
                    <button
                      disabled={!elig.eligible || applyingId === d.id}
                      onClick={() => handleApply(d.id)}
                      className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 text-white hover:bg-indigo-700 disabled:bg-slate-200 disabled:text-slate-500 disabled:cursor-not-allowed transition-colors"
                    >
                      {applyingId === d.id && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                      {elig.eligible ? 'Apply Now' : 'Not Eligible'}
                    </button>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
