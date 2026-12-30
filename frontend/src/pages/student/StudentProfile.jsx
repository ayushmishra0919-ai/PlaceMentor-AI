import { useEffect, useState } from 'react'
import { Save, Plus, Trash2, UploadCloud, FileText, Loader2, CheckCircle2, Sparkles } from 'lucide-react'
import api, { extractErrorMessage } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'
import { LoadingState, PageHeader } from '../../components/UI'

export default function StudentProfile() {
  const { refreshUser } = useAuth()
  const toast = useToast()
  const [student, setStudent] = useState(null)
  const [resume, setResume] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [uploading, setUploading] = useState(false)

  const [form, setForm] = useState({})
  const [newSkill, setNewSkill] = useState({ skill_name: '', category: 'technical', proficiency: 'intermediate' })
  const [newCert, setNewCert] = useState({ title: '', issuer: '', issue_date: '', credential_url: '' })
  const [newProj, setNewProj] = useState({ title: '', description: '', tech_stack: '', project_url: '' })

  const fetchProfile = async () => {
    try {
      const [pRes, rRes] = await Promise.all([api.get('/students/me'), api.get('/students/me/resume')])
      const s = pRes.data.student
      setStudent(s)
      setResume(rRes.data.resume)
      setForm({
        full_name: s.full_name || '',
        phone: s.phone || '',
        college_name: s.college_name || '',
        branch: s.branch || 'CSE',
        graduation_year: s.graduation_year || 2026,
        cgpa: s.cgpa ?? 0,
        active_backlogs: s.active_backlogs ?? 0,
        internship_count: s.internship_count ?? 0,
        internship_months: s.internship_months ?? 0,
        tenth_percentage: s.tenth_percentage ?? '',
        twelfth_percentage: s.twelfth_percentage ?? '',
        bio: s.bio || '',
        linkedin_url: s.linkedin_url || '',
        github_url: s.github_url || '',
        portfolio_url: s.portfolio_url || '',
      })
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchProfile()
  }, [])

  const handleSaveProfile = async (e) => {
    e.preventDefault()
    setSaving(true)
    try {
      await api.put('/students/me', form)
      await fetchProfile()
      await refreshUser()
      toast.success('Profile updated successfully!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const handleAddSkill = async (e) => {
    e.preventDefault()
    if (!newSkill.skill_name.trim()) return
    try {
      await api.post('/students/me/skills', newSkill)
      setNewSkill({ skill_name: '', category: 'technical', proficiency: 'intermediate' })
      fetchProfile()
      toast.success('Skill saved!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const handleDeleteSkill = async (id) => {
    try {
      await api.delete(`/students/me/skills/${id}`)
      fetchProfile()
      toast.info('Skill removed.')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const handleAddCert = async (e) => {
    e.preventDefault()
    try {
      await api.post('/students/me/certifications', newCert)
      setNewCert({ title: '', issuer: '', issue_date: '', credential_url: '' })
      fetchProfile()
      toast.success('Certification added!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const handleDeleteCert = async (id) => {
    try {
      await api.delete(`/students/me/certifications/${id}`)
      fetchProfile()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const handleAddProj = async (e) => {
    e.preventDefault()
    try {
      await api.post('/students/me/projects', newProj)
      setNewProj({ title: '', description: '', tech_stack: '', project_url: '' })
      fetchProfile()
      toast.success('Project added!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const handleDeleteProj = async (id) => {
    try {
      await api.delete(`/students/me/projects/${id}`)
      fetchProfile()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const handleResumeUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    const fd = new FormData()
    fd.append('resume', file)
    setUploading(true)
    try {
      const res = await api.post('/students/me/resume', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setResume(res.data.resume)
      toast.success('Resume uploaded & analyzed with NLP!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }

  if (loading) return <LoadingState label="Loading your academic profile..." />

  return (
    <div className="space-y-6">
      <PageHeader
        title="My Profile & Resume"
        subtitle="Keep your academics, skills, projects, and resume up to date for automatic eligibility & AI matching."
      />

      {/* Resume Upload Card */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-start gap-3.5">
            <div className="p-3 rounded-xl bg-indigo-50 text-indigo-600">
              <FileText className="w-6 h-6" />
            </div>
            <div>
              <h2 className="text-base font-semibold text-slate-900">Resume Upload (PDF or DOCX, max 5 MB)</h2>
              {resume ? (
                <p className="text-xs text-slate-600 mt-1 flex flex-wrap items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  <span className="font-medium text-slate-800">{resume.original_filename}</span>
                  <span>· {(resume.file_size_bytes / 1024).toFixed(1)} KB</span>
                  {resume.analysis?.resume_quality_score != null && (
                    <span className="px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 font-semibold font-mono">
                      Score: {resume.analysis.resume_quality_score}/100
                    </span>
                  )}
                </p>
              ) : (
                <p className="text-xs text-slate-500 mt-1">No resume uploaded yet. Uploading powers NLP analysis & TF-IDF job matching.</p>
              )}
            </div>
          </div>
          <label className="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium cursor-pointer transition-colors shrink-0">
            {uploading ? <Loader2 className="w-4 h-4 animate-spin" /> : <UploadCloud className="w-4 h-4" />}
            <span>{uploading ? 'Analyzing...' : resume ? 'Replace Resume' : 'Upload Resume'}</span>
            <input type="file" accept=".pdf,.docx" onChange={handleResumeUpload} className="hidden" disabled={uploading} />
          </label>
        </div>

        {resume?.analysis?.extracted_skills?.length > 0 && (
          <div className="mt-4 pt-4 border-t border-slate-100">
            <p className="text-xs font-medium text-slate-600 flex items-center gap-1.5 mb-2">
              <Sparkles className="w-3.5 h-3.5 text-indigo-500" /> Extracted Skills from Active Resume
            </p>
            <div className="flex flex-wrap gap-1.5">
              {resume.analysis.extracted_skills.map((sk) => (
                <span key={sk} className="px-2.5 py-0.5 rounded-full bg-indigo-50 text-indigo-700 text-xs font-medium border border-indigo-100">
                  {sk}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Personal & Academic Form */}
      <form onSubmit={handleSaveProfile} className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-5">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="text-base font-semibold text-slate-900">Academic & Personal Details</h2>
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium disabled:opacity-60"
          >
            {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
            Save Changes
          </button>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[
            ['full_name', 'Full Name', 'text'],
            ['phone', 'Phone', 'text'],
            ['college_name', 'College Name', 'text'],
          ].map(([key, label, type]) => (
            <div key={key}>
              <label className="block text-xs font-medium text-slate-700 mb-1">{label}</label>
              <input
                type={type}
                value={form[key] ?? ''}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
              />
            </div>
          ))}
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Branch</label>
            <select
              value={form.branch}
              onChange={(e) => setForm({ ...form, branch: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white focus:border-indigo-500 outline-none"
            >
              {['CSE', 'IT', 'ECE', 'EE', 'ME', 'DS', 'AI', 'CE'].map((b) => (
                <option key={b} value={b}>{b}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Graduation Year</label>
            <input
              type="number"
              value={form.graduation_year}
              onChange={(e) => setForm({ ...form, graduation_year: Number(e.target.value) })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">CGPA (0–10)</label>
            <input
              type="number"
              step="0.01"
              min="0"
              max="10"
              value={form.cgpa}
              onChange={(e) => setForm({ ...form, cgpa: Number(e.target.value) })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Active Backlogs</label>
            <input
              type="number"
              min="0"
              max="20"
              value={form.active_backlogs}
              onChange={(e) => setForm({ ...form, active_backlogs: Number(e.target.value) })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Internship Count</label>
            <input
              type="number"
              min="0"
              value={form.internship_count}
              onChange={(e) => setForm({ ...form, internship_count: Number(e.target.value) })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Internship Duration (months)</label>
            <input
              type="number"
              min="0"
              value={form.internship_months}
              onChange={(e) => setForm({ ...form, internship_months: Number(e.target.value) })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">GitHub URL</label>
            <input
              type="url"
              placeholder="https://github.com/username"
              value={form.github_url}
              onChange={(e) => setForm({ ...form, github_url: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">LinkedIn URL</label>
            <input
              type="url"
              placeholder="https://linkedin.com/in/username"
              value={form.linkedin_url}
              onChange={(e) => setForm({ ...form, linkedin_url: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Portfolio URL</label>
            <input
              type="url"
              placeholder="https://yourportfolio.dev"
              value={form.portfolio_url}
              onChange={(e) => setForm({ ...form, portfolio_url: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Professional Summary / Bio</label>
          <textarea
            rows={3}
            value={form.bio}
            onChange={(e) => setForm({ ...form, bio: e.target.value })}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
          />
        </div>
      </form>

      {/* Skills Manager */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs">
        <h2 className="text-base font-semibold text-slate-900 mb-4">Technical & Soft Skills</h2>
        <form onSubmit={handleAddSkill} className="flex flex-wrap gap-2.5 mb-4">
          <input
            placeholder="Skill name (e.g. Python, SQL, Docker)"
            value={newSkill.skill_name}
            onChange={(e) => setNewSkill({ ...newSkill, skill_name: e.target.value })}
            className="flex-1 min-w-[200px] rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-indigo-500"
          />
          <select
            value={newSkill.category}
            onChange={(e) => setNewSkill({ ...newSkill, category: e.target.value })}
            className="rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white"
          >
            <option value="technical">Technical</option>
            <option value="soft">Soft Skill</option>
            <option value="tool">Tool</option>
            <option value="domain">Domain</option>
          </select>
          <select
            value={newSkill.proficiency}
            onChange={(e) => setNewSkill({ ...newSkill, proficiency: e.target.value })}
            className="rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white"
          >
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
          <button type="submit" className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-slate-900 text-white text-sm font-medium hover:bg-slate-800">
            <Plus className="w-4 h-4" /> Add Skill
          </button>
        </form>
        <div className="flex flex-wrap gap-2">
          {(student?.skills || []).map((sk) => (
            <div
              key={sk.id}
              className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full border border-slate-200 bg-slate-50 text-xs"
            >
              <span className="font-semibold text-slate-800">{sk.skill_name}</span>
              <span className="text-slate-400 capitalize">({sk.proficiency})</span>
              <button onClick={() => handleDeleteSkill(sk.id)} className="text-slate-400 hover:text-rose-600">
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Projects & Certifications */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-4">
          <h2 className="text-base font-semibold text-slate-900">Projects</h2>
          <form onSubmit={handleAddProj} className="space-y-2.5">
            <input
              required
              placeholder="Project Title"
              value={newProj.title}
              onChange={(e) => setNewProj({ ...newProj, title: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none"
            />
            <input
              placeholder="Tech stack (e.g. Python, Flask, React)"
              value={newProj.tech_stack}
              onChange={(e) => setNewProj({ ...newProj, tech_stack: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none"
            />
            <textarea
              required
              rows={2}
              placeholder="Brief project description & impact"
              value={newProj.description}
              onChange={(e) => setNewProj({ ...newProj, description: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none"
            />
            <button type="submit" className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-slate-900 text-white text-xs font-semibold">
              <Plus className="w-3.5 h-3.5" /> Add Project
            </button>
          </form>
          <div className="space-y-2.5 pt-2 border-t border-slate-100">
            {(student?.projects || []).map((p) => (
              <div key={p.id} className="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex items-start justify-between gap-2">
                <div>
                  <p className="text-sm font-semibold text-slate-900">{p.title}</p>
                  {p.tech_stack && <p className="text-[11px] font-mono text-indigo-600 mt-0.5">{p.tech_stack}</p>}
                  <p className="text-xs text-slate-600 mt-1">{p.description}</p>
                </div>
                <button onClick={() => handleDeleteProj(p.id)} className="text-slate-400 hover:text-rose-600 shrink-0">
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-4">
          <h2 className="text-base font-semibold text-slate-900">Certifications</h2>
          <form onSubmit={handleAddCert} className="space-y-2.5">
            <input
              required
              placeholder="Certification Title"
              value={newCert.title}
              onChange={(e) => setNewCert({ ...newCert, title: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none"
            />
            <div className="grid grid-cols-2 gap-2.5">
              <input
                required
                placeholder="Issuer (e.g. Coursera)"
                value={newCert.issuer}
                onChange={(e) => setNewCert({ ...newCert, issuer: e.target.value })}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none"
              />
              <input
                type="date"
                value={newCert.issue_date}
                onChange={(e) => setNewCert({ ...newCert, issue_date: e.target.value })}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none"
              />
            </div>
            <button type="submit" className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-slate-900 text-white text-xs font-semibold">
              <Plus className="w-3.5 h-3.5" /> Add Certification
            </button>
          </form>
          <div className="space-y-2.5 pt-2 border-t border-slate-100">
            {(student?.certifications || []).map((c) => (
              <div key={c.id} className="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex items-start justify-between gap-2">
                <div>
                  <p className="text-sm font-semibold text-slate-900">{c.title}</p>
                  <p className="text-xs text-slate-500">{c.issuer} {c.issue_date ? `· ${c.issue_date}` : ''}</p>
                </div>
                <button onClick={() => handleDeleteCert(c.id)} className="text-slate-400 hover:text-rose-600 shrink-0">
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
