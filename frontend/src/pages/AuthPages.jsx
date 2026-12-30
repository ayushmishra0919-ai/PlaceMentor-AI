import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { GraduationCap, Loader2, ArrowLeft, KeyRound, Mail, ShieldCheck } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import api, { extractErrorMessage } from '../services/api'

function AuthShell({ title, subtitle, children }) {
  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center py-10 px-4">
      <div className="sm:mx-auto sm:w-full sm:max-w-md mb-6 text-center">
        <Link to="/" className="inline-flex items-center gap-2.5 mb-4">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-600 to-sky-500 flex items-center justify-center shadow-sm">
            <GraduationCap className="w-6 h-6 text-white" />
          </div>
          <span className="text-xl font-bold tracking-tight text-slate-900">PlaceMentor AI</span>
        </Link>
        <h1 className="text-2xl font-bold text-slate-900">{title}</h1>
        <p className="mt-1.5 text-sm text-slate-500">{subtitle}</p>
      </div>
      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8">
          {children}
        </div>
        <div className="mt-4 text-center">
          <Link to="/" className="inline-flex items-center gap-1.5 text-xs text-slate-500 hover:text-indigo-600">
            <ArrowLeft className="w-3.5 h-3.5" /> Back to home
          </Link>
        </div>
      </div>
    </div>
  )
}

export function LoginPage() {
  const { login } = useAuth()
  const toast = useToast()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const user = await login(email.trim(), password)
      toast.success(`Welcome back, ${user.full_name}!`)
      navigate(user.role === 'officer' ? '/officer' : '/student', { replace: true })
    } catch (err) {
      setError(extractErrorMessage(err, 'Invalid credentials.'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthShell title="Sign in to your portal" subtitle="Students and Placement Officers use the same secure login">
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <div className="rounded-xl bg-rose-50 border border-rose-200 px-3.5 py-2.5 text-xs text-rose-700 font-medium">
            {error}
          </div>
        )}
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Email address</label>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@college.edu"
            className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 outline-none"
          />
        </div>
        <div>
          <div className="flex items-center justify-between mb-1">
            <label className="block text-xs font-medium text-slate-700">Password</label>
            <Link to="/forgot-password" className="text-xs text-indigo-600 hover:underline">
              Forgot password?
            </Link>
          </div>
          <input
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter password"
            className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 outline-none"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full flex items-center justify-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white py-2.5 text-sm font-semibold transition-colors disabled:opacity-60"
        >
          {loading && <Loader2 className="w-4 h-4 animate-spin" />}
          Sign In
        </button>
      </form>

      <div className="mt-6 rounded-xl bg-slate-50 border border-slate-200 p-3.5">
        <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 flex items-center gap-1.5 mb-2">
          <ShieldCheck className="w-3.5 h-3.5 text-indigo-600" /> Demo Accounts (Local Seeder)
        </p>
        <div className="space-y-1.5 text-xs text-slate-600">
          <div className="flex items-center justify-between gap-2">
            <span>Student: <code className="font-mono text-slate-800">student@placementor.demo</code></span>
            <button
              type="button"
              onClick={() => setEmail('student@placementor.demo')}
              className="text-indigo-600 hover:underline font-medium"
            >
              Fill email
            </button>
          </div>
          <div className="flex items-center justify-between gap-2">
            <span>Officer: <code className="font-mono text-slate-800">officer@placementor.demo</code></span>
            <button
              type="button"
              onClick={() => setEmail('officer@placementor.demo')}
              className="text-indigo-600 hover:underline font-medium"
            >
              Fill email
            </button>
          </div>
          <p className="text-[11px] text-slate-500 pt-1">
            Use the password configured via <code className="font-mono">DEMO_*_PASSWORD</code> in <code className="font-mono">.env</code> (see README).
          </p>
        </div>
      </div>

      <p className="mt-5 text-center text-xs text-slate-600">
        New student?{' '}
        <Link to="/register" className="text-indigo-600 font-semibold hover:underline">
          Create an account
        </Link>
      </p>
    </AuthShell>
  )
}

export function RegisterPage() {
  const { register } = useAuth()
  const toast = useToast()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    roll_number: '',
    branch: 'CSE',
    graduation_year: 2026,
    cgpa: '7.5',
    active_backlogs: 0,
    college_name: 'PlaceMentor Institute of Technology',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const update = (k, v) => setForm((prev) => ({ ...prev, [k]: v }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await register({
        ...form,
        graduation_year: Number(form.graduation_year),
        cgpa: Number(form.cgpa),
        active_backlogs: Number(form.active_backlogs),
      })
      toast.success('Account created! Complete your profile and upload a resume.')
      navigate('/student', { replace: true })
    } catch (err) {
      setError(extractErrorMessage(err, 'Registration failed.'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthShell title="Student Registration" subtitle="Create your academic profile to access placement drives & AI tools">
      <form onSubmit={handleSubmit} className="space-y-3.5">
        {error && (
          <div className="rounded-xl bg-rose-50 border border-rose-200 px-3.5 py-2.5 text-xs text-rose-700 font-medium">
            {error}
          </div>
        )}
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Full Name</label>
          <input
            required
            value={form.full_name}
            onChange={(e) => update('full_name', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">College Email</label>
          <input
            type="email"
            required
            value={form.email}
            onChange={(e) => update('email', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
          />
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Roll Number</label>
            <input
              required
              value={form.roll_number}
              onChange={(e) => update('roll_number', e.target.value)}
              placeholder="PM2026CSE099"
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Branch</label>
            <select
              value={form.branch}
              onChange={(e) => update('branch', e.target.value)}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none bg-white"
            >
              {['CSE', 'IT', 'ECE', 'EE', 'ME', 'DS', 'AI', 'CE'].map((b) => (
                <option key={b} value={b}>{b}</option>
              ))}
            </select>
          </div>
        </div>
        <div className="grid grid-cols-3 gap-3">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Grad Year</label>
            <input
              type="number"
              required
              min="2015"
              max="2035"
              value={form.graduation_year}
              onChange={(e) => update('graduation_year', e.target.value)}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">CGPA (0-10)</label>
            <input
              type="number"
              step="0.01"
              min="0"
              max="10"
              required
              value={form.cgpa}
              onChange={(e) => update('cgpa', e.target.value)}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Backlogs</label>
            <input
              type="number"
              min="0"
              max="20"
              required
              value={form.active_backlogs}
              onChange={(e) => update('active_backlogs', e.target.value)}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
            />
          </div>
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Password (min 8 chars, letters + digits)</label>
          <input
            type="password"
            required
            value={form.password}
            onChange={(e) => update('password', e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 outline-none"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full flex items-center justify-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white py-2.5 text-sm font-semibold transition-colors disabled:opacity-60"
        >
          {loading && <Loader2 className="w-4 h-4 animate-spin" />}
          Create Student Account
        </button>
      </form>
      <p className="mt-5 text-center text-xs text-slate-600">
        Already registered?{' '}
        <Link to="/login" className="text-indigo-600 font-semibold hover:underline">
          Sign in
        </Link>
      </p>
    </AuthShell>
  )
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await api.post('/auth/forgot-password', { email })
      setResult(res.data)
    } catch (err) {
      setError(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthShell title="Reset your password" subtitle="Request a secure one-time password reset token">
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && <div className="rounded-xl bg-rose-50 border border-rose-200 p-3 text-xs text-rose-700">{error}</div>}
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Registered Email</label>
          <div className="relative">
            <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-xl border border-slate-300 pl-9 pr-3 py-2.5 text-sm outline-none focus:border-indigo-500"
            />
          </div>
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white py-2.5 text-sm font-semibold disabled:opacity-60"
        >
          {loading ? 'Requesting...' : 'Request Reset Token'}
        </button>
      </form>
      {result && (
        <div className="mt-4 rounded-xl bg-emerald-50 border border-emerald-200 p-3.5 text-xs text-emerald-900 space-y-2">
          <p>{result.message}</p>
          {result.dev_reset_token && (
            <>
              <p className="font-mono break-all bg-white p-2 rounded-lg border border-emerald-200 text-[11px]">
                {result.dev_reset_token}
              </p>
              <Link
                to={`/reset-password?token=${encodeURIComponent(result.dev_reset_token)}`}
                className="inline-block font-semibold text-indigo-700 hover:underline"
              >
                Continue to Reset Password &rarr;
              </Link>
            </>
          )}
        </div>
      )}
      <p className="mt-4 text-center text-xs">
        <Link to="/login" className="text-indigo-600 hover:underline">Back to Sign In</Link>
      </p>
    </AuthShell>
  )
}

export function ResetPasswordPage() {
  const navigate = useNavigate()
  const toast = useToast()
  const initialToken = new URLSearchParams(window.location.search).get('token') || ''
  const [token, setToken] = useState(initialToken)
  const [newPassword, setNewPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await api.post('/auth/reset-password', { token, new_password: newPassword })
      toast.success('Password reset successfully! Please sign in.')
      navigate('/login')
    } catch (err) {
      setError(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthShell title="Set a new password" subtitle="Paste your one-time token and choose a strong password">
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && <div className="rounded-xl bg-rose-50 border border-rose-200 p-3 text-xs text-rose-700">{error}</div>}
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Reset Token</label>
          <div className="relative">
            <KeyRound className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              required
              value={token}
              onChange={(e) => setToken(e.target.value)}
              className="w-full rounded-xl border border-slate-300 pl-9 pr-3 py-2.5 text-xs font-mono outline-none focus:border-indigo-500"
            />
          </div>
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">New Password</label>
          <input
            type="password"
            required
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            className="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-indigo-500"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white py-2.5 text-sm font-semibold disabled:opacity-60"
        >
          {loading ? 'Updating...' : 'Update Password'}
        </button>
      </form>
    </AuthShell>
  )
}
