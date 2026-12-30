import { Link } from 'react-router-dom'
import {
  GraduationCap,
  Sparkles,
  BarChart3,
  ShieldCheck,
  Briefcase,
  FileSearch,
  Bot,
  CheckCircle2,
  ArrowRight,
  Database,
  BrainCircuit,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function LandingPage() {
  const { user } = useAuth()
  const dashPath = user?.role === 'officer' ? '/officer' : '/student'

  const features = [
    {
      icon: CheckCircle2,
      title: 'Automatic Eligibility Engine',
      desc: 'Evaluates CGPA, active backlogs, eligible branches, graduation year, and canonical required skills with exact pass/fail reasons.',
      color: 'bg-emerald-50 text-emerald-600',
    },
    {
      icon: FileSearch,
      title: 'AI Resume Analyzer (NLP)',
      desc: 'Extracts text from PDF & DOCX resumes, identifies skills, education, projects & certifications, and highlights missing job requirements.',
      color: 'bg-indigo-50 text-indigo-600',
    },
    {
      icon: Sparkles,
      title: 'TF-IDF Job Recommendations',
      desc: 'Ranks open placement drives using Scikit-learn TF-IDF vectorization, cosine similarity, and transparent skill-overlap explanations.',
      color: 'bg-sky-50 text-sky-600',
    },
    {
      icon: Bot,
      title: 'Context-Aware AI Assistant',
      desc: 'Answers student questions from live database eligibility & application records, with optional LLM API and honest local fallback.',
      color: 'bg-violet-50 text-violet-600',
    },
    {
      icon: BarChart3,
      title: 'Placement Analytics & BI',
      desc: 'Pandas & NumPy dashboards covering branch rates, company hiring, monthly trends, CGPA bands, conversion funnels, and CSV exports.',
      color: 'bg-amber-50 text-amber-600',
    },
    {
      icon: ShieldCheck,
      title: 'Dedicated QA Testing Suite',
      desc: 'Manage test cases, log executions, export QA reports, and run the live Pytest suite covering unit, API, RBAC, and AI checks.',
      color: 'bg-rose-50 text-rose-600',
    },
  ]

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Top Nav */}
      <nav className="sticky top-0 z-30 bg-white/85 backdrop-blur-md border-b border-slate-200/80">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-600 to-sky-500 flex items-center justify-center shadow-sm">
              <GraduationCap className="w-5 h-5 text-white" />
            </div>
            <div>
              <span className="font-bold text-base tracking-tight text-slate-900">PlaceMentor AI</span>
              <span className="hidden sm:inline text-xs text-slate-500 ml-2 border-l border-slate-300 pl-2">
                Placement Management & Analytics
              </span>
            </div>
          </Link>
          <div className="flex items-center gap-3">
            {user ? (
              <Link
                to={dashPath}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition-colors"
              >
                Open Dashboard <ArrowRight className="w-4 h-4" />
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-4 py-2 rounded-xl text-sm font-medium text-slate-700 hover:bg-slate-100 transition-colors"
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition-colors shadow-xs"
                >
                  Student Register
                </Link>
              </>
            )}
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative overflow-hidden bg-slate-950 text-white">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,_rgba(79,70,229,0.28),_transparent_55%),radial-gradient(ellipse_at_bottom_left,_rgba(14,165,233,0.2),_transparent_50%)]" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 py-20 lg:py-24 grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/15 border border-indigo-400/30 text-indigo-200 text-xs font-medium mb-6">
              <Sparkles className="w-3.5 h-3.5" />
              Full-Stack · AI/ML · Data Analytics · Automated QA
            </div>
            <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight leading-tight">
              Intelligent College Placement Management,{' '}
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-300 to-sky-300">
                Powered by Real AI & Analytics
              </span>
            </h1>
            <p className="mt-5 text-base sm:text-lg text-slate-300 max-w-2xl leading-relaxed">
              PlaceMentor AI unifies students and placement officers in one production-grade platform —
              combining automated eligibility checks, NLP resume analysis, TF-IDF job matching, ML placement
              prediction, interactive BI dashboards, and a live Pytest QA portal.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                to="/login"
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-indigo-500 hover:bg-indigo-400 text-white font-semibold text-sm transition-colors shadow-lg shadow-indigo-900/30"
              >
                Launch Portal <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/register"
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-white font-semibold text-sm transition-colors"
              >
                Create Student Account
              </Link>
            </div>
          </div>

          <div className="lg:col-span-5">
            <div className="rounded-2xl bg-slate-900/90 border border-slate-800 p-6 shadow-2xl space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                  Three Integrated Portals
                </span>
                <span className="text-[11px] font-mono text-emerald-400">REST API + SQL</span>
              </div>
              {[
                { icon: Briefcase, title: 'Student Portal', sub: 'Profile, Resume Upload, Eligibility, Drives & Round Tracking' },
                { icon: Database, title: 'Placement Officer Portal', sub: 'Companies, Drives, Filters, Applications & CSV Reports' },
                { icon: BrainCircuit, title: 'AI, Analytics & QA Studio', sub: 'NLP, TF-IDF, RandomForest ML, Pandas BI & Pytest Suite' },
              ].map((p) => (
                <div key={p.title} className="flex items-start gap-3.5 p-3.5 rounded-xl bg-slate-800/60 border border-slate-700/60">
                  <div className="p-2 rounded-lg bg-indigo-500/20 text-indigo-300 shrink-0">
                    <p.icon className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="text-sm font-semibold text-white">{p.title}</h3>
                    <p className="text-xs text-slate-400 mt-0.5">{p.sub}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Feature Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-20">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <h2 className="text-3xl font-bold tracking-tight text-slate-900">
            Built for Real-World Placement Workflows
          </h2>
          <p className="mt-3 text-slate-600 text-sm sm:text-base">
            Every KPI, eligibility rule, recommendation, and test execution is backed by real Python services and relational database persistence.
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((f) => (
            <div
              key={f.title}
              className="bg-white rounded-2xl border border-slate-200 p-6 hover:border-indigo-300 hover:shadow-md transition-all"
            >
              <div className={`w-11 h-11 rounded-xl flex items-center justify-center mb-4 ${f.color}`}>
                <f.icon className="w-5 h-5" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">{f.title}</h3>
              <p className="mt-2 text-sm text-slate-600 leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <p>
            <strong className="text-slate-700">PlaceMentor AI</strong> — Built with React, Vite, Tailwind, Flask, SQLAlchemy, MySQL, Scikit-learn, Pandas & Pytest.
          </p>
          <p>Demo datasets are synthetic and labeled clearly for academic/interview demonstration.</p>
        </div>
      </footer>
    </div>
  )
}
