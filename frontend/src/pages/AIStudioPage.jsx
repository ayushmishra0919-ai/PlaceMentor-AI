import { useEffect, useState } from 'react'
import {
  FileSearch,
  Sparkles,
  Target,
  Bot,
  MessageSquareCode,
  BrainCircuit,
  UploadCloud,
  Loader2,
  Send,
  AlertTriangle,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts'
import api, { extractErrorMessage } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import { LoadingState, PageHeader, StatusBadge } from '../components/UI'

const TABS = [
  { id: 'resume', label: 'Resume Analyzer', icon: FileSearch },
  { id: 'recommendations', label: 'Job Recommendations', icon: Sparkles },
  { id: 'skillgap', label: 'Skill Gap Analysis', icon: Target },
  { id: 'chatbot', label: 'AI Chatbot', icon: Bot },
  { id: 'interview', label: 'Interview Prep', icon: MessageSquareCode },
  { id: 'predict', label: 'ML Prediction', icon: BrainCircuit },
]

export default function AIStudioPage() {
  const { user } = useAuth()
  const toast = useToast()
  const [activeTab, setActiveTab] = useState('resume')
  const [aiStatus, setAiStatus] = useState(null)
  const [drives, setDrives] = useState([])
  const [students, setStudents] = useState([])
  const [selectedStudentId, setSelectedStudentId] = useState('')

  // Resume analyzer
  const [resumeFile, setResumeFile] = useState(null)
  const [resumeText, setResumeText] = useState('')
  const [resumeDriveId, setResumeDriveId] = useState('')
  const [resumeResult, setResumeResult] = useState(null)
  const [resumeLoading, setResumeLoading] = useState(false)

  // Recommendations
  const [recsData, setRecsData] = useState(null)
  const [recsLoading, setRecsLoading] = useState(false)

  // Skill Gap
  const [gapDriveId, setGapDriveId] = useState('')
  const [gapRole, setGapRole] = useState('Python Developer')
  const [gapResult, setGapResult] = useState(null)
  const [gapLoading, setGapLoading] = useState(false)

  // Chatbot
  const [chatInput, setChatInput] = useState('')
  const [chatMessages, setChatMessages] = useState([
    { role: 'assistant', text: 'Hi! Ask me about your eligibility, open drives, application status, missing skills, resume tips, or interview preparation.' },
  ])
  const [chatLoading, setChatLoading] = useState(false)
  const [chatMeta, setChatMeta] = useState(null)

  // Interview prep
  const [intRole, setIntRole] = useState('Python Developer')
  const [intDomain, setIntDomain] = useState('Python')
  const [intDifficulty, setIntDifficulty] = useState('medium')
  const [intResult, setIntResult] = useState(null)
  const [intLoading, setIntLoading] = useState(false)
  const [expandedQ, setExpandedQ] = useState(0)

  // ML Prediction
  const [predForm, setPredForm] = useState({
    cgpa: 8.2, active_backlogs: 0, skills_count: 8, projects_count: 2,
    certifications_count: 2, internship_count: 1, internship_months: 3, branch: 'CSE',
  })
  const [predResult, setPredResult] = useState(null)
  const [predLoading, setPredLoading] = useState(false)

  useEffect(() => {
    const init = async () => {
      try {
        const [stRes, dRes] = await Promise.all([api.get('/ai/status'), api.get('/drives?status=open')])
        setAiStatus(stRes.data)
        setDrives(dRes.data.drives || [])
        if (user?.role === 'officer') {
          const stuRes = await api.get('/students')
          const list = stuRes.data.students || []
          setStudents(list)
          if (list[0]) setSelectedStudentId(String(list[0].id))
        }
      } catch (err) {
        toast.error(extractErrorMessage(err))
      }
    }
    init()
  }, [user, toast])

  useEffect(() => {
    if (activeTab === 'recommendations') {
      loadRecommendations()
    } else if (activeTab === 'predict' && !predResult) {
      loadPredMetrics()
    }
  }, [activeTab, selectedStudentId])

  const loadRecommendations = async () => {
    setRecsLoading(true)
    try {
      const params = user?.role === 'officer' && selectedStudentId ? { student_id: selectedStudentId } : {}
      const res = await api.get('/ai/recommendations', { params })
      setRecsData(res.data)
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setRecsLoading(false)
    }
  }

  const runResumeAnalyze = async (e) => {
    e.preventDefault()
    setResumeLoading(true)
    try {
      let res
      if (resumeFile) {
        const fd = new FormData()
        fd.append('resume', resumeFile)
        if (resumeDriveId) fd.append('drive_id', resumeDriveId)
        res = await api.post('/ai/resume-analyze', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
      } else {
        res = await api.post('/ai/resume-analyze', {
          resume_text: resumeText,
          drive_id: resumeDriveId || undefined,
        })
      }
      setResumeResult(res.data.analysis)
      toast.success('Resume analysis complete!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setResumeLoading(false)
    }
  }

  const runSkillGap = async (e) => {
    e.preventDefault()
    setGapLoading(true)
    try {
      const payload = {
        target_role: gapRole,
        drive_id: gapDriveId || undefined,
        student_id: user?.role === 'officer' && selectedStudentId ? Number(selectedStudentId) : undefined,
      }
      const res = await api.post('/ai/skill-gap', payload)
      setGapResult(res.data.analysis)
      toast.success('Skill gap report saved!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setGapLoading(false)
    }
  }

  const sendChat = async (e, quickPrompt) => {
    if (e) e.preventDefault()
    const msg = (quickPrompt || chatInput).trim()
    if (!msg) return
    setChatMessages((prev) => [...prev, { role: 'user', text: msg }])
    setChatInput('')
    setChatLoading(true)
    try {
      const res = await api.post('/ai/chat', { message: msg })
      setChatMeta(res.data)
      setChatMessages((prev) => [...prev, { role: 'assistant', text: res.data.reply }])
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setChatLoading(false)
    }
  }

  const runInterviewPrep = async (e) => {
    e.preventDefault()
    setIntLoading(true)
    try {
      const res = await api.post('/ai/interview-prep', {
        job_role: intRole, domain: intDomain, difficulty: intDifficulty, count: 6,
      })
      setIntResult(res.data)
      setExpandedQ(0)
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setIntLoading(false)
    }
  }

  const loadPredMetrics = async () => {
    setPredLoading(true)
    try {
      const res = await api.get('/ai/predict/metrics')
      setPredResult(res.data)
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setPredLoading(false)
    }
  }

  const runPrediction = async (e) => {
    e.preventDefault()
    setPredLoading(true)
    try {
      const res = await api.post('/ai/predict', predForm)
      setPredResult(res.data)
      toast.success('ML placement estimate computed!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setPredLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI Studio & Placement Assistant"
        subtitle="Real Python NLP, TF-IDF Cosine Similarity, Skill Gap Mapping, Chatbot, Interview Prep, and Scikit-learn ML Prediction."
        actions={
          aiStatus?.llm && (
            <span className={`px-3 py-1.5 rounded-full text-xs font-semibold border ${
              aiStatus.llm.configured
                ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                : 'bg-amber-50 text-amber-800 border-amber-200'
            }`}>
              {aiStatus.llm.configured
                ? `LLM Active: ${aiStatus.llm.provider} (${aiStatus.llm.model})`
                : 'LLM Mode: Local Knowledge & DB Fallback (No API Key)'}
            </span>
          )
        }
      />

      {/* Officer Student Selector */}
      {user?.role === 'officer' && (activeTab === 'recommendations' || activeTab === 'skillgap') && (
        <div className="bg-white rounded-2xl border border-slate-200 px-4 py-3 flex flex-wrap items-center gap-3 text-sm">
          <span className="text-xs font-semibold text-slate-600">Inspecting student:</span>
          <select
            value={selectedStudentId}
            onChange={(e) => setSelectedStudentId(e.target.value)}
            className="rounded-xl border border-slate-300 px-3 py-1.5 text-sm bg-white"
          >
            {students.map((s) => (
              <option key={s.id} value={s.id}>{s.full_name} ({s.branch}, CGPA {s.cgpa})</option>
            ))}
          </select>
        </div>
      )}

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 bg-white p-2 rounded-2xl border border-slate-200 shadow-xs">
        {TABS.map((t) => {
          const active = activeTab === t.id
          return (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id)}
              className={`inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs sm:text-sm font-medium transition-all ${
                active ? 'bg-indigo-600 text-white shadow-xs' : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
              }`}
            >
              <t.icon className="w-4 h-4" /> {t.label}
            </button>
          )
        })}
      </div>

      {/* 1. Resume Analyzer */}
      {activeTab === 'resume' && (
        <div className="grid lg:grid-cols-12 gap-6">
          <form onSubmit={runResumeAnalyze} className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-xs">
            <h2 className="text-base font-semibold text-slate-900">Upload or Paste Resume</h2>
            <label className="flex flex-col items-center justify-center border-2 border-dashed border-slate-300 rounded-2xl p-6 text-center hover:border-indigo-400 hover:bg-indigo-50/30 transition-colors cursor-pointer">
              <UploadCloud className="w-8 h-8 text-indigo-500 mb-2" />
              <p className="text-sm font-medium text-slate-700">{resumeFile ? resumeFile.name : 'Choose PDF or DOCX (max 5 MB)'}</p>
              <p className="text-xs text-slate-400 mt-0.5">Validated for extension & file signature</p>
              <input type="file" accept=".pdf,.docx" onChange={(e) => setResumeFile(e.target.files?.[0] || null)} className="hidden" />
            </label>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Or paste resume text</label>
              <textarea
                rows={4}
                placeholder="Paste plain resume text to analyze without uploading a file..."
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Compare against target drive (optional)</label>
              <select value={resumeDriveId} onChange={(e) => setResumeDriveId(e.target.value)} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
                <option value="">General Fresher Review</option>
                {drives.map((d) => <option key={d.id} value={d.id}>{d.company_name} — {d.job_title}</option>)}
              </select>
            </div>
            <button type="submit" disabled={resumeLoading} className="w-full inline-flex items-center justify-center gap-2 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold disabled:opacity-60">
              {resumeLoading && <Loader2 className="w-4 h-4 animate-spin" />}
              Analyze Resume with NLP
            </button>
          </form>

          <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
            {!resumeResult ? (
              <div className="h-full flex flex-col items-center justify-center py-16 text-center text-slate-400">
                <FileSearch className="w-10 h-10 mb-2 opacity-60" />
                <p className="text-sm font-medium text-slate-600">No analysis run yet</p>
                <p className="text-xs mt-1">Upload a PDF/DOCX or paste text to inspect extracted skills, sections & gaps.</p>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">NLP Analysis Results</h3>
                    <p className="text-xs text-slate-500">{resumeResult.word_count} words parsed</p>
                  </div>
                  <div className="text-right">
                    <span className="text-2xl font-bold font-mono text-indigo-600">{resumeResult.resume_quality_score}</span>
                    <span className="text-xs text-slate-400">/100</span>
                    {resumeResult.job_skill_match_percentage != null && (
                      <p className="text-[11px] text-emerald-700 font-medium">Job match: {resumeResult.job_skill_match_percentage}%</p>
                    )}
                  </div>
                </div>

                <div>
                  <p className="text-xs font-semibold text-slate-700 mb-1.5">Extracted Skills ({resumeResult.extracted_skills.length})</p>
                  <div className="flex flex-wrap gap-1.5">
                    {resumeResult.extracted_skills.map((s) => <span key={s} className="px-2.5 py-0.5 rounded-full bg-indigo-50 text-indigo-700 text-xs font-medium">{s}</span>)}
                  </div>
                </div>

                {(resumeResult.matched_skills.length > 0 || resumeResult.missing_skills.length > 0) && (
                  <div className="grid sm:grid-cols-2 gap-3">
                    <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200">
                      <p className="text-xs font-semibold text-emerald-800 mb-1">Matched Job Skills</p>
                      <p className="text-xs text-emerald-700">{resumeResult.matched_skills.join(', ') || 'None'}</p>
                    </div>
                    <div className="p-3 rounded-xl bg-rose-50 border border-rose-200">
                      <p className="text-xs font-semibold text-rose-800 mb-1">Missing Job Skills</p>
                      <p className="text-xs text-rose-700">{resumeResult.missing_skills.join(', ') || 'None — great match!'}</p>
                    </div>
                  </div>
                )}

                <div>
                  <p className="text-xs font-semibold text-slate-700 mb-1.5">Feedback & Suggested Improvements</p>
                  <ul className="space-y-1.5 text-xs text-slate-600 list-disc list-inside">
                    {resumeResult.feedback.map((f, i) => <li key={`f${i}`}>{f}</li>)}
                    {resumeResult.suggested_improvements.map((t, i) => <li key={`i${i}`} className="text-indigo-900">{t}</li>)}
                  </ul>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* 2. Job Recommendations */}
      {activeTab === 'recommendations' && (
        <div className="space-y-4">
          <div className="rounded-xl bg-sky-50 border border-sky-200 px-4 py-3 text-xs text-sky-900 flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-sky-600" />
            <span>
              <strong>Methodology:</strong> {recsData?.method || 'TF-IDF Vectorization + Cosine Similarity'}.
              Match percentage measures profile-to-job similarity — <strong>NOT selection probability</strong>.
            </span>
          </div>
          {recsLoading ? (
            <LoadingState label="Computing TF-IDF cosine similarities..." />
          ) : (
            <div className="grid md:grid-cols-2 gap-4">
              {(recsData?.recommendations || []).map((rec) => (
                <div key={rec.drive_id} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-3">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-wide text-indigo-600">{rec.company_name}</p>
                      <h3 className="text-base font-bold text-slate-900">{rec.job_title}</h3>
                      <p className="text-xs text-slate-500">{rec.location} · {rec.package_lpa} LPA</p>
                    </div>
                    <div className="text-right">
                      <p className="text-2xl font-bold font-mono text-indigo-600">{rec.similarity_score}%</p>
                      <StatusBadge status={rec.eligibility_status} />
                    </div>
                  </div>
                  <p className="text-xs text-slate-600">{rec.explanation}</p>
                  <div className="grid grid-cols-2 gap-2 text-[11px] bg-slate-50 rounded-xl p-2.5 border border-slate-200/70">
                    <div>TF-IDF Cosine: <strong className="font-mono">{rec.tfidf_cosine_pct}%</strong></div>
                    <div>Skill Overlap: <strong className="font-mono">{rec.skill_overlap_pct}%</strong></div>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {rec.matching_skills.map((s) => <span key={s} className="px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 text-[11px]">{s}</span>)}
                    {rec.missing_skills.map((s) => <span key={s} className="px-2 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200 text-[11px]">Missing: {s}</span>)}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* 3. Skill Gap Analysis */}
      {activeTab === 'skillgap' && (
        <div className="grid lg:grid-cols-12 gap-6">
          <form onSubmit={runSkillGap} className="lg:col-span-4 bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-xs h-fit">
            <h2 className="text-base font-semibold text-slate-900">Target Role Benchmark</h2>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Preset Role</label>
              <select value={gapRole} onChange={(e) => { setGapRole(e.target.value); setGapDriveId('') }} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
                {['Software Developer', 'Python Developer', 'Data Analyst', 'AI/ML Engineer', 'QA Engineer', 'Full Stack Developer'].map((r) => (
                  <option key={r} value={r}>{r}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Or specific placement drive</label>
              <select value={gapDriveId} onChange={(e) => setGapDriveId(e.target.value)} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
                <option value="">Use Preset Role Above</option>
                {drives.map((d) => <option key={d.id} value={d.id}>{d.company_name} — {d.job_title}</option>)}
              </select>
            </div>
            <button type="submit" disabled={gapLoading} className="w-full py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold disabled:opacity-60">
              {gapLoading ? 'Analyzing...' : 'Generate Skill Gap Report'}
            </button>
          </form>

          <div className="lg:col-span-8 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
            {!gapResult ? (
              <div className="py-14 text-center text-slate-400">
                <Target className="w-10 h-10 mx-auto mb-2 opacity-60" />
                <p className="text-sm font-medium text-slate-600">Select a target role or drive to generate a personalized roadmap.</p>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <div>
                    <h3 className="text-base font-bold text-slate-900">{gapResult.target_role}</h3>
                    <p className="text-xs text-slate-500 mt-0.5">{gapResult.summary}</p>
                  </div>
                  <div className="text-right">
                    <span className="text-2xl font-bold font-mono text-indigo-600">{gapResult.readiness_score}%</span>
                    <p className="text-[11px] text-slate-500">Readiness</p>
                  </div>
                </div>
                <div className="space-y-2.5">
                  {gapResult.learning_priorities.length === 0 ? (
                    <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-sm text-emerald-800 flex items-center gap-2">
                      <CheckCircle2 className="w-5 h-5" /> You already cover every required skill at intermediate/advanced level!
                    </div>
                  ) : (
                    gapResult.learning_priorities.map((lp) => (
                      <div key={lp.skill} className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 flex items-start justify-between gap-3">
                        <div>
                          <p className="text-sm font-semibold text-slate-900">{lp.skill}</p>
                          <p className="text-xs text-slate-600 mt-0.5">{lp.recommendation}</p>
                        </div>
                        <StatusBadge status={lp.priority} />
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* 4. AI Chatbot */}
      {activeTab === 'chatbot' && (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden flex flex-col h-[540px]">
          <div className="px-5 py-3 bg-slate-50 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
              <Bot className="w-5 h-5 text-indigo-600" /> PlaceMentor AI Placement Assistant
            </div>
            <span className="text-[11px] text-slate-500">
              {chatMeta ? chatMeta.disclosure : 'Uses live DB context + configured LLM API or honest local fallback'}
            </span>
          </div>
          <div className="flex-1 overflow-y-auto p-5 space-y-3">
            {chatMessages.map((m, i) => (
              <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[82%] rounded-2xl px-4 py-2.5 text-sm whitespace-pre-line leading-relaxed ${
                  m.role === 'user' ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-800 border border-slate-200'
                }`}>
                  {m.text}
                </div>
              </div>
            ))}
            {chatLoading && <div className="text-xs text-slate-400 italic">Thinking using live database records...</div>}
          </div>
          <div className="px-5 pt-2 pb-1 flex flex-wrap gap-1.5 border-t border-slate-100">
            {['Which drives am I eligible for?', 'What is my application status?', 'What skills am I missing?', 'How to improve my resume?'].map((q) => (
              <button key={q} onClick={() => sendChat(null, q)} className="px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 hover:bg-indigo-100 text-[11px] font-medium">
                {q}
              </button>
            ))}
          </div>
          <form onSubmit={sendChat} className="p-4 flex gap-2">
            <input
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              placeholder="Ask about eligibility, drives, skills, or interview prep..."
              className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm outline-none focus:border-indigo-500"
            />
            <button type="submit" disabled={chatLoading} className="px-4 py-2.5 rounded-xl bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-60">
              <Send className="w-4 h-4" />
            </button>
          </form>
        </div>
      )}

      {/* 5. Interview Prep */}
      {activeTab === 'interview' && (
        <div className="space-y-4">
          <form onSubmit={runInterviewPrep} className="bg-white rounded-2xl border border-slate-200 p-4 grid sm:grid-cols-4 gap-3 shadow-xs">
            <input value={intRole} onChange={(e) => setIntRole(e.target.value)} placeholder="Target role" className="rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            <select value={intDomain} onChange={(e) => setIntDomain(e.target.value)} className="rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
              {['All', 'Python', 'SQL', 'OOP', 'Data Analytics', 'QA Testing', 'Software Development', 'HR'].map((d) => <option key={d} value={d}>{d}</option>)}
            </select>
            <select value={intDifficulty} onChange={(e) => setIntDifficulty(e.target.value)} className="rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
              <option value="all">All Difficulties</option>
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
            <button type="submit" disabled={intLoading} className="rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold py-2">
              {intLoading ? 'Generating...' : 'Generate Questions'}
            </button>
          </form>

          {intResult && (
            <div className="space-y-3">
              <p className="text-xs text-slate-500 px-1">{intResult.disclosure}</p>
              {intResult.questions.map((q, idx) => (
                <div key={idx} className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-xs">
                  <button
                    onClick={() => setExpandedQ(expandedQ === idx ? -1 : idx)}
                    className="w-full px-5 py-4 flex items-start justify-between gap-4 text-left hover:bg-slate-50"
                  >
                    <div>
                      <div className="flex items-center gap-2 mb-1">
                        <span className="px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 text-[10px] font-semibold">{q.domain}</span>
                        <StatusBadge status={q.difficulty} />
                      </div>
                      <p className="text-sm font-semibold text-slate-900">{q.question}</p>
                    </div>
                    {expandedQ === idx ? <ChevronUp className="w-5 h-5 text-slate-400 shrink-0" /> : <ChevronDown className="w-5 h-5 text-slate-400 shrink-0" />}
                  </button>
                  {expandedQ === idx && (
                    <div className="px-5 pb-4 pt-1 border-t border-slate-100 bg-slate-50/70 space-y-2">
                      <p className="text-xs text-slate-700 leading-relaxed"><strong>Model Answer:</strong> {q.answer}</p>
                      {q.tip && <p className="text-xs text-indigo-700"><strong>Interview Tip:</strong> {q.tip}</p>}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* 6. ML Placement Prediction */}
      {activeTab === 'predict' && (
        <div className="space-y-5">
          <div className="rounded-xl bg-amber-50 border border-amber-200 px-4 py-3 text-xs text-amber-900 flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-amber-600" />
            <span>
              <strong>Disclaimer:</strong> {predResult?.disclaimer || 'Predictions are statistical estimates, NOT guarantees. Synthetic demo records do not represent real historical college placements.'}
            </span>
          </div>

          <div className="grid lg:grid-cols-12 gap-6">
            <form onSubmit={runPrediction} className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 space-y-3 shadow-xs">
              <h2 className="text-base font-semibold text-slate-900">Estimator Inputs</h2>
              <div className="grid grid-cols-2 gap-3">
                {[
                  ['cgpa', 'CGPA (0-10)', '0.1'],
                  ['active_backlogs', 'Active Backlogs', '1'],
                  ['skills_count', 'Skills Count', '1'],
                  ['projects_count', 'Projects Count', '1'],
                  ['certifications_count', 'Certifications', '1'],
                  ['internship_count', 'Internships', '1'],
                  ['internship_months', 'Intern Months', '1'],
                ].map(([k, lbl, step]) => (
                  <div key={k}>
                    <label className="block text-[11px] font-medium text-slate-600 mb-1">{lbl}</label>
                    <input
                      type="number"
                      step={step}
                      min="0"
                      value={predForm[k]}
                      onChange={(e) => setPredForm({ ...predForm, [k]: Number(e.target.value) })}
                      className="w-full rounded-xl border border-slate-300 px-3 py-1.5 text-sm"
                    />
                  </div>
                ))}
                <div>
                  <label className="block text-[11px] font-medium text-slate-600 mb-1">Branch</label>
                  <select value={predForm.branch} onChange={(e) => setPredForm({ ...predForm, branch: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-1.5 text-sm bg-white">
                    {['CSE', 'IT', 'ECE', 'EE', 'ME', 'DS'].map((b) => <option key={b} value={b}>{b}</option>)}
                  </select>
                </div>
              </div>
              <button type="submit" disabled={predLoading} className="w-full py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold">
                {predLoading ? 'Evaluating Model...' : 'Estimate Placement Probability'}
              </button>
              {predResult?.prediction && (
                <div className="p-4 rounded-xl bg-indigo-50 border border-indigo-200 text-center">
                  <p className="text-xs font-semibold uppercase tracking-wide text-indigo-600">Estimated Placement Probability</p>
                  <p className="text-3xl font-extrabold font-mono text-indigo-900 mt-1">{predResult.prediction.estimated_probability_pct}%</p>
                  <p className="text-xs text-indigo-700 mt-0.5">{predResult.prediction.estimate_band}</p>
                </div>
              )}
            </form>

            <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-semibold text-slate-900">Model Evaluation & Feature Importance</h2>
                <span className="text-[11px] font-mono text-slate-500">RandomForest Pipeline</span>
              </div>
              {predResult && !predResult.model_ready ? (
                <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-800">{predResult.reason}</div>
              ) : predResult?.metrics ? (
                <>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
                    {[
                      ['Accuracy', predResult.metrics.accuracy],
                      ['Precision', predResult.metrics.precision],
                      ['Recall', predResult.metrics.recall],
                      ['F1 Score', predResult.metrics.f1_score],
                    ].map(([lbl, val]) => (
                      <div key={lbl} className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                        <p className="text-[11px] text-slate-500">{lbl}</p>
                        <p className="text-lg font-bold font-mono text-slate-900">{(val * 100).toFixed(1)}%</p>
                      </div>
                    ))}
                  </div>
                  <p className="text-[11px] text-slate-500">
                    Train/test split: {predResult.dataset_summary.train_samples} / {predResult.dataset_summary.test_samples} records. {predResult.dataset_summary.leakage_guard}
                  </p>
                  <div className="h-56">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={predResult.feature_importances.slice(0, 7)} layout="vertical" margin={{ top: 5, right: 20, left: 40, bottom: 5 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" horizontal={false} />
                        <XAxis type="number" tick={{ fontSize: 11 }} />
                        <YAxis dataKey="feature" type="category" width={110} tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Bar dataKey="importance" fill="#4f46e5" radius={[0, 6, 6, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </>
              ) : (
                <LoadingState label="Training & evaluating Scikit-learn pipeline..." />
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
