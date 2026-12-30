import { useEffect, useState } from 'react'
import { Download, Plus } from 'lucide-react'
import api, { downloadAuthenticatedCsv, extractErrorMessage } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import { LoadingState, Modal, PageHeader, StatusBadge } from '../../components/UI'

export default function OfficerApplications() {
  const toast = useToast()
  const [apps, setApps] = useState([])
  const [statusFilter, setStatusFilter] = useState('all')
  const [loading, setLoading] = useState(true)
  const [roundModal, setRoundModal] = useState(null)
  const [roundForm, setRoundForm] = useState({ round_name: 'Technical Interview', scheduled_date: '', status: 'scheduled', feedback: '' })

  const loadApps = async () => {
    setLoading(true)
    try {
      const res = await api.get('/applications', { params: statusFilter === 'all' ? {} : { status: statusFilter } })
      setApps(res.data.applications || [])
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadApps()
  }, [statusFilter])

  const handleStatusChange = async (appId, newStatus) => {
    try {
      await api.put(`/applications/${appId}/status`, { status: newStatus })
      toast.success(`Application updated to ${newStatus}.`)
      loadApps()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const handleAddRound = async (e) => {
    e.preventDefault()
    try {
      await api.post(`/applications/${roundModal.id}/rounds`, roundForm)
      toast.success('Recruitment round added!')
      setRoundModal(null)
      loadApps()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Application & Round Management"
        subtitle="Update recruitment statuses, schedule interview rounds, and track final selections."
        actions={
          <button
            onClick={() => downloadAuthenticatedCsv('/analytics/export/csv?report_type=applications', 'placementor_applications.csv')}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl border border-slate-300 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <Download className="w-4 h-4" /> Export CSV
          </button>
        }
      />

      <div className="flex flex-wrap gap-2">
        {['all', 'applied', 'shortlisted', 'interviewing', 'offered', 'selected', 'rejected'].map((st) => (
          <button
            key={st}
            onClick={() => setStatusFilter(st)}
            className={`px-3.5 py-1.5 rounded-full text-xs font-semibold capitalize border transition-colors ${
              statusFilter === st ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
            }`}
          >
            {st}
          </button>
        ))}
      </div>

      {loading ? (
        <LoadingState />
      ) : (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-slate-50 text-xs uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-5 py-3">Student</th>
                  <th className="px-5 py-3">Company & Drive</th>
                  <th className="px-5 py-3">Rounds</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {apps.map((a) => (
                  <tr key={a.id} className="hover:bg-slate-50/70">
                    <td className="px-5 py-3.5">
                      <p className="font-semibold text-slate-900">{a.student_name}</p>
                      <p className="text-xs text-slate-500">{a.student_roll} · {a.student_branch} ({a.student_cgpa})</p>
                    </td>
                    <td className="px-5 py-3.5">
                      <p className="font-medium text-slate-900">{a.company_name}</p>
                      <p className="text-xs text-slate-500">{a.job_title} · {a.offered_package_lpa || a.package_lpa} LPA</p>
                    </td>
                    <td className="px-5 py-3.5 text-xs text-slate-600">
                      {a.rounds?.length || 0} round(s)
                    </td>
                    <td className="px-5 py-3.5">
                      <select
                        value={a.status}
                        onChange={(e) => handleStatusChange(a.id, e.target.value)}
                        className="rounded-lg border border-slate-300 px-2.5 py-1 text-xs font-medium bg-white"
                      >
                        {['applied', 'shortlisted', 'interviewing', 'offered', 'selected', 'rejected', 'withdrawn'].map((st) => (
                          <option key={st} value={st}>{st}</option>
                        ))}
                      </select>
                      <div className="mt-1"><StatusBadge status={a.status} /></div>
                    </td>
                    <td className="px-5 py-3.5 text-right">
                      <button
                        onClick={() => {
                          setRoundForm({ round_name: 'Technical Interview', scheduled_date: '', status: 'scheduled', feedback: '' })
                          setRoundModal(a)
                        }}
                        className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-slate-900 text-white text-xs font-medium hover:bg-slate-800"
                      >
                        <Plus className="w-3.5 h-3.5" /> Add Round
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <Modal open={Boolean(roundModal)} onClose={() => setRoundModal(null)} title="Schedule / Log Recruitment Round" subtitle={`${roundModal?.student_name || ''} — ${roundModal?.company_name || ''}`} size="md">
        <form onSubmit={handleAddRound} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Round Name *</label>
            <input required value={roundForm.round_name} onChange={(e) => setRoundForm({ ...roundForm, round_name: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Date</label>
              <input type="date" value={roundForm.scheduled_date} onChange={(e) => setRoundForm({ ...roundForm, scheduled_date: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Round Status</label>
              <select value={roundForm.status} onChange={(e) => setRoundForm({ ...roundForm, status: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
                <option value="scheduled">Scheduled</option>
                <option value="passed">Passed</option>
                <option value="failed">Failed</option>
                <option value="pending">Pending</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Feedback</label>
            <textarea rows={2} value={roundForm.feedback} onChange={(e) => setRoundForm({ ...roundForm, feedback: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div className="flex justify-end gap-2">
            <button type="button" onClick={() => setRoundModal(null)} className="px-4 py-2 rounded-xl border border-slate-300 text-sm">Cancel</button>
            <button type="submit" className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium">Save Round</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
