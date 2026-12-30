import { useEffect, useState } from 'react'
import { Plus, Pencil, Trash2, Search, Building2, Globe, Mail } from 'lucide-react'
import api, { extractErrorMessage } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import { EmptyState, LoadingState, Modal, PageHeader } from '../../components/UI'

const emptyForm = {
  name: '', industry: '', website: '', location: '', description: '', hr_contact_name: '', hr_contact_email: '',
}

export default function OfficerCompanies() {
  const toast = useToast()
  const [companies, setCompanies] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(emptyForm)
  const [saving, setSaving] = useState(false)

  const loadCompanies = async () => {
    setLoading(true)
    try {
      const res = await api.get('/companies', { params: { search } })
      setCompanies(res.data.companies || [])
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    const t = setTimeout(loadCompanies, 200)
    return () => clearTimeout(t)
  }, [search])

  const openCreate = () => {
    setEditing(null)
    setForm(emptyForm)
    setModalOpen(true)
  }

  const openEdit = (c) => {
    setEditing(c)
    setForm({
      name: c.name || '',
      industry: c.industry || '',
      website: c.website || '',
      location: c.location || '',
      description: c.description || '',
      hr_contact_name: c.hr_contact_name || '',
      hr_contact_email: c.hr_contact_email || '',
    })
    setModalOpen(true)
  }

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    try {
      if (editing) {
        await api.put(`/companies/${editing.id}`, form)
        toast.success('Company updated!')
      } else {
        await api.post('/companies', form)
        toast.success('Company added!')
      }
      setModalOpen(false)
      loadCompanies()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (c) => {
    if (!window.confirm(`Delete ${c.name}? This will remove its linked drives.`)) return
    try {
      await api.delete(`/companies/${c.id}`)
      toast.info('Company deleted.')
      loadCompanies()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Partner Companies"
        subtitle="Add, edit, and manage recruiting organizations participating in campus placements."
        actions={
          <button onClick={openCreate} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
            <Plus className="w-4 h-4" /> Add Company
          </button>
        }
      />

      <div className="relative max-w-md">
        <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search company, industry, or city..."
          className="w-full rounded-xl border border-slate-300 bg-white pl-9 pr-3 py-2 text-sm outline-none focus:border-indigo-500"
        />
      </div>

      {loading ? (
        <LoadingState />
      ) : companies.length === 0 ? (
        <EmptyState icon={Building2} title="No companies found" />
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
          {companies.map((c) => (
            <div key={c.id} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs flex flex-col">
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <span className="inline-block text-[11px] font-semibold uppercase tracking-wide text-indigo-600">{c.industry}</span>
                  <h3 className="text-base font-bold text-slate-900 mt-0.5 truncate">{c.name}</h3>
                  <p className="text-xs text-slate-500">{c.location || 'Location not set'}</p>
                </div>
                <div className="flex gap-1 shrink-0">
                  <button onClick={() => openEdit(c)} className="p-1.5 rounded-lg text-slate-400 hover:text-indigo-600 hover:bg-indigo-50" aria-label="Edit">
                    <Pencil className="w-4 h-4" />
                  </button>
                  <button onClick={() => handleDelete(c)} className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50" aria-label="Delete">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
              <p className="mt-3 text-xs text-slate-600 line-clamp-3 flex-1">{c.description}</p>
              <div className="mt-4 pt-3 border-t border-slate-100 space-y-1 text-xs text-slate-500">
                {c.hr_contact_email && (
                  <p className="flex items-center gap-1.5 truncate"><Mail className="w-3.5 h-3.5" /> {c.hr_contact_name ? `${c.hr_contact_name} · ` : ''}{c.hr_contact_email}</p>
                )}
                {c.website && (
                  <a href={c.website} target="_blank" rel="noreferrer" className="flex items-center gap-1.5 text-indigo-600 hover:underline truncate">
                    <Globe className="w-3.5 h-3.5" /> {c.website}
                  </a>
                )}
                <p className="pt-1 font-medium text-slate-700">
                  {c.drives_count} total drive(s) · {c.open_drives_count} open
                </p>
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={editing ? 'Edit Company' : 'Add Partner Company'}>
        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-3.5">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Company Name *</label>
              <input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-indigo-500" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Industry *</label>
              <input required value={form.industry} onChange={(e) => setForm({ ...form, industry: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-indigo-500" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Location</label>
              <input value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-indigo-500" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Website</label>
              <input type="url" placeholder="https://..." value={form.website} onChange={(e) => setForm({ ...form, website: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-indigo-500" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">HR Contact Name</label>
              <input value={form.hr_contact_name} onChange={(e) => setForm({ ...form, hr_contact_name: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-indigo-500" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">HR Contact Email</label>
              <input type="email" value={form.hr_contact_email} onChange={(e) => setForm({ ...form, hr_contact_email: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-indigo-500" />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Description</label>
            <textarea rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-indigo-500" />
          </div>
          <div className="flex justify-end gap-2.5 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="px-4 py-2 rounded-xl border border-slate-300 text-sm font-medium text-slate-700">Cancel</button>
            <button type="submit" disabled={saving} className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60">
              {saving ? 'Saving...' : editing ? 'Update Company' : 'Create Company'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
