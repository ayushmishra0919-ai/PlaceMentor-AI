import { useEffect, useState } from 'react'
import { Plus, Pencil, Trash2, Users, CheckCircle2, XCircle } from 'lucide-react'
import api, { extractErrorMessage } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import { LoadingState, Modal, PageHeader, StatusBadge } from '../../components/UI'

const emptyDrive = {
  company_id: '', job_title: '', job_type: 'full_time', package_lpa: '10', location: 'Bengaluru, India',
  academic_year: '2025-26', min_cgpa: '7.0', max_backlogs: '0', eligible_branches: 'CSE, IT, ECE',
  eligible_grad_years: '2026', required_skills: 'Python, SQL', job_description: '',
  application_deadline: '2026-12-31', openings: '5', status: 'open',
}

export default function OfficerDrives() {
  const toast = useToast()
  const [drives, setDrives] = useState([])
  const [companies, setCompanies] = useState([])
  const [loading, setLoading] = useState(true)
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(emptyDrive)
  const [eligModal, setEligModal] = useState(null)
  const [eligLoading, setEligLoading] = useState(false)
  const [eligTab, setEligTab] = useState('eligible')

  const loadAll = async () => {
    setLoading(true)
    try {
      const [dRes, cRes] = await Promise.all([api.get('/drives'), api.get('/companies')])
      setDrives(dRes.data.drives || [])
      setCompanies(cRes.data.companies || [])
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAll()
  }, [])

  const openCreate = () => {
    setEditing(null)
    setForm({ ...emptyDrive, company_id: companies[0]?.id || '' })
    setModalOpen(true)
  }

  const openEdit = (d) => {
    setEditing(d)
    setForm({
      company_id: d.company_id,
      job_title: d.job_title,
      job_type: d.job_type,
      package_lpa: String(d.package_lpa),
      location: d.location,
      academic_year: d.academic_year,
      min_cgpa: String(d.min_cgpa),
      max_backlogs: String(d.max_backlogs),
      eligible_branches: d.eligible_branches.join(', '),
      eligible_grad_years: d.eligible_grad_years.join(', '),
      required_skills: d.required_skills.join(', '),
      job_description: d.job_description,
      application_deadline: d.application_deadline,
      openings: String(d.openings),
      status: d.status,
    })
    setModalOpen(true)
  }

  const handleSave = async (e) => {
    e.preventDefault()
    try {
      const payload = {
        ...form,
        company_id: Number(form.company_id),
        package_lpa: Number(form.package_lpa),
        min_cgpa: Number(form.min_cgpa),
        max_backlogs: Number(form.max_backlogs),
        openings: Number(form.openings),
      }
      if (editing) {
        await api.put(`/drives/${editing.id}`, payload)
        toast.success('Drive updated!')
      } else {
        await api.post('/drives', payload)
        toast.success('Placement drive created!')
      }
      setModalOpen(false)
      loadAll()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const handleDelete = async (d) => {
    if (!window.confirm(`Delete drive "${d.job_title}"?`)) return
    try {
      await api.delete(`/drives/${d.id}`)
      toast.info('Drive deleted.')
      loadAll()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const viewEligibility = async (drive) => {
    setEligTab('eligible')
    setEligModal({ drive, data: null })
    setEligLoading(true)
    try {
      const res = await api.get(`/drives/${drive.id}/eligibility`)
      setEligModal({ drive, data: res.data })
    } catch (err) {
      toast.error(extractErrorMessage(err))
      setEligModal(null)
    } finally {
      setEligLoading(false)
    }
  }

  if (loading) return <LoadingState />

  return (
    <div className="space-y-6">
      <PageHeader
        title="Placement Drives & Eligibility"
        subtitle="Create drives, configure automatic eligibility criteria, and inspect eligible vs ineligible students."
        actions={
          <button onClick={openCreate} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Create Drive
          </button>
        }
      />

      <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 text-xs uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-5 py-3">Drive & Company</th>
                <th className="px-5 py-3">Package</th>
                <th className="px-5 py-3">Criteria</th>
                <th className="px-5 py-3">Skills</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {drives.map((d) => (
                <tr key={d.id} className="hover:bg-slate-50/70">
                  <td className="px-5 py-3.5">
                    <p className="font-semibold text-slate-900">{d.job_title}</p>
                    <p className="text-xs text-slate-500">{d.company_name} · Due {d.application_deadline}</p>
                  </td>
                  <td className="px-5 py-3.5 font-mono font-semibold text-slate-800 whitespace-nowrap">{d.package_lpa} LPA</td>
                  <td className="px-5 py-3.5 text-xs text-slate-600">
                    <div>CGPA ≥ <strong className="font-mono">{d.min_cgpa}</strong> · Backlogs ≤ <strong className="font-mono">{d.max_backlogs}</strong></div>
                    <div className="text-slate-500">{d.eligible_branches.join(', ')}</div>
                  </td>
                  <td className="px-5 py-3.5">
                    <div className="flex flex-wrap gap-1 max-w-[200px]">
                      {d.required_skills.slice(0, 4).map((s) => (
                        <span key={s} className="px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 text-[10px] font-medium">{s}</span>
                      ))}
                      {d.required_skills.length > 4 && <span className="text-[10px] text-slate-400">+{d.required_skills.length - 4}</span>}
                    </div>
                  </td>
                  <td className="px-5 py-3.5"><StatusBadge status={d.status} /></td>
                  <td className="px-5 py-3.5">
                    <div className="flex items-center justify-end gap-1.5">
                      <button
                        onClick={() => viewEligibility(d)}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-indigo-50 text-indigo-700 hover:bg-indigo-100 text-xs font-medium"
                      >
                        <Users className="w-3.5 h-3.5" /> Eligibility
                      </button>
                      <button onClick={() => openEdit(d)} className="p-1.5 rounded-lg text-slate-400 hover:text-indigo-600 hover:bg-indigo-50"><Pencil className="w-4 h-4" /></button>
                      <button onClick={() => handleDelete(d)} className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50"><Trash2 className="w-4 h-4" /></button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create / Edit Modal */}
      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={editing ? 'Edit Placement Drive' : 'Create Placement Drive'}>
        <form onSubmit={handleSave} className="space-y-3.5">
          <div className="grid sm:grid-cols-2 gap-3.5">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Company *</label>
              <select required value={form.company_id} onChange={(e) => setForm({ ...form, company_id: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
                {companies.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Job Title *</label>
              <input required value={form.job_title} onChange={(e) => setForm({ ...form, job_title: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Package (LPA) *</label>
              <input type="number" step="0.1" required value={form.package_lpa} onChange={(e) => setForm({ ...form, package_lpa: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Location *</label>
              <input required value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Min CGPA *</label>
              <input type="number" step="0.1" min="0" max="10" required value={form.min_cgpa} onChange={(e) => setForm({ ...form, min_cgpa: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Max Backlogs *</label>
              <input type="number" min="0" required value={form.max_backlogs} onChange={(e) => setForm({ ...form, max_backlogs: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Eligible Branches (comma-sep)</label>
              <input value={form.eligible_branches} onChange={(e) => setForm({ ...form, eligible_branches: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Grad Years (comma-sep)</label>
              <input value={form.eligible_grad_years} onChange={(e) => setForm({ ...form, eligible_grad_years: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Deadline *</label>
              <input type="date" required value={form.application_deadline} onChange={(e) => setForm({ ...form, application_deadline: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Status</label>
              <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
                <option value="open">Open</option>
                <option value="closed">Closed</option>
                <option value="completed">Completed</option>
                <option value="draft">Draft</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Required Skills (comma-sep)</label>
            <input value={form.required_skills} onChange={(e) => setForm({ ...form, required_skills: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Job Description</label>
            <textarea rows={3} value={form.job_description} onChange={(e) => setForm({ ...form, job_description: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="px-4 py-2 rounded-xl border border-slate-300 text-sm">Cancel</button>
            <button type="submit" className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700">Save Drive</button>
          </div>
        </form>
      </Modal>

      {/* Eligibility Inspector Modal */}
      <Modal
        open={Boolean(eligModal)}
        onClose={() => setEligModal(null)}
        title={`Eligibility Report: ${eligModal?.drive?.job_title || ''}`}
        subtitle={eligModal?.drive?.company_name}
        size="xl"
      >
        {eligLoading ? (
          <LoadingState label="Running automatic eligibility engine on all students..." />
        ) : eligModal?.data ? (
          <div className="space-y-4">
            <div className="grid grid-cols-3 gap-3">
              <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-center">
                <p className="text-xs text-slate-500">Total Evaluated</p>
                <p className="text-xl font-bold font-mono">{eligModal.data.summary.total_students}</p>
              </div>
              <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-center">
                <p className="text-xs text-emerald-700">Eligible</p>
                <p className="text-xl font-bold font-mono text-emerald-700">{eligModal.data.summary.eligible_count}</p>
              </div>
              <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-center">
                <p className="text-xs text-rose-700">Not Eligible</p>
                <p className="text-xl font-bold font-mono text-rose-700">{eligModal.data.summary.ineligible_count}</p>
              </div>
            </div>

            <div className="flex gap-2 border-b border-slate-200">
              <button onClick={() => setEligTab('eligible')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${eligTab === 'eligible' ? 'border-emerald-600 text-emerald-700' : 'border-transparent text-slate-500'}`}>
                <CheckCircle2 className="w-3.5 h-3.5 inline mr-1" /> Eligible ({eligModal.data.summary.eligible_count})
              </button>
              <button onClick={() => setEligTab('ineligible')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${eligTab === 'ineligible' ? 'border-rose-600 text-rose-700' : 'border-transparent text-slate-500'}`}>
                <XCircle className="w-3.5 h-3.5 inline mr-1" /> Not Eligible ({eligModal.data.summary.ineligible_count})
              </button>
            </div>

            <div className="space-y-2 max-h-96 overflow-y-auto">
              {(eligTab === 'eligible' ? eligModal.data.eligible_students : eligModal.data.ineligible_students).map((s) => (
                <div key={s.id} className="p-3 rounded-xl border border-slate-200 bg-slate-50/70 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  <div>
                    <p className="text-sm font-semibold text-slate-900">{s.full_name} <span className="font-mono text-xs text-slate-500">({s.roll_number})</span></p>
                    <p className="text-xs text-slate-600">{s.branch} · CGPA {s.cgpa} · Backlogs: {s.active_backlogs}</p>
                    {eligTab === 'ineligible' && s.eligibility?.reasons?.length > 0 && (
                      <p className="text-[11px] text-rose-700 mt-1">{s.eligibility.reasons.join(' • ')}</p>
                    )}
                  </div>
                  <StatusBadge status={s.eligibility.status} />
                </div>
              ))}
            </div>
          </div>
        ) : null}
      </Modal>
    </div>
  )
}
