import { useEffect, useState } from 'react'
import {
  ShieldCheck, Play, Plus, Download, CheckCircle2, XCircle, AlertCircle, Clock, Loader2, Terminal,
} from 'lucide-react'
import api, { downloadAuthenticatedCsv, extractErrorMessage } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import { LoadingState, Modal, PageHeader, StatCard, StatusBadge } from '../components/UI'

export default function QADashboardPage() {
  const { user } = useAuth()
  const toast = useToast()
  const isOfficer = user?.role === 'officer'

  const [summaryData, setSummaryData] = useState(null)
  const [cases, setCases] = useState([])
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({ status: 'all', priority: 'all', module: 'all' })

  const [createOpen, setCreateOpen] = useState(false)
  const [newCase, setNewCase] = useState({
    module: 'Authentication', scenario: '', preconditions: '', test_steps: '', expected_result: '', priority: 'high',
  })

  const [execModal, setExecModal] = useState(null)
  const [execForm, setExecForm] = useState({ status: 'pass', actual_result: '', execution_type: 'manual' })

  const [pytestRunning, setPytestRunning] = useState(false)
  const [pytestResult, setPytestResult] = useState(null)

  const loadAll = async () => {
    setLoading(true)
    try {
      const [sRes, cRes] = await Promise.all([
        api.get('/qa/summary'),
        api.get('/qa/test-cases', { params: filters }),
      ])
      setSummaryData(sRes.data)
      setCases(cRes.data.test_cases || [])
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAll()
  }, [filters])

  const handleCreateCase = async (e) => {
    e.preventDefault()
    try {
      await api.post('/qa/test-cases', newCase)
      toast.success('Test case created (initialized as Not Run).')
      setCreateOpen(false)
      setNewCase({ module: 'Authentication', scenario: '', preconditions: '', test_steps: '', expected_result: '', priority: 'high' })
      loadAll()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const handleExecute = async (e) => {
    e.preventDefault()
    try {
      await api.post(`/qa/test-cases/${execModal.id}/execute`, execForm)
      toast.success(`Logged execution result: ${execForm.status.toUpperCase()}`)
      setExecModal(null)
      loadAll()
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const runPytestSuite = async () => {
    setPytestRunning(true)
    setPytestResult(null)
    try {
      const res = await api.post('/qa/run-automated')
      setPytestResult(res.data)
      if (res.data.status === 'pass') {
        toast.success(`Pytest passed (${res.data.results.passed}/${res.data.results.total}) in ${res.data.duration_ms} ms!`)
      } else {
        toast.error(`Pytest completed with failures (${res.data.results.failed} failed).`)
      }
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setPytestRunning(false)
    }
  }

  if (loading && !summaryData) return <LoadingState label="Loading QA test management suite..." />
  const summary = summaryData?.summary || {}
  const modules = Array.from(new Set((summaryData?.by_module || []).map((m) => m.module)))

  return (
    <div className="space-y-6">
      <PageHeader
        title="QA Testing & Quality Dashboard"
        subtitle="Manage manual test scenarios, log real execution results, export QA reports, and run live Pytest suites."
        actions={
          isOfficer && (
            <>
              <button
                onClick={() => downloadAuthenticatedCsv('/qa/export/csv', 'placementor_qa_report.csv')}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-300 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50"
              >
                <Download className="w-3.5 h-3.5" /> Export QA CSV
              </button>
              <button
                onClick={() => setCreateOpen(true)}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-indigo-200 bg-indigo-50 text-indigo-700 text-xs font-semibold hover:bg-indigo-100"
              >
                <Plus className="w-3.5 h-3.5" /> New Test Case
              </button>
              <button
                onClick={runPytestSuite}
                disabled={pytestRunning}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-xs font-semibold disabled:opacity-60"
              >
                {pytestRunning ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5" />}
                Run Automated Pytest
              </button>
            </>
          )
        }
      />

      {/* KPI Row */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        <StatCard label="Total Test Cases" value={summary.total_tests ?? 0} icon={ShieldCheck} accent="indigo" />
        <StatCard label="Passed" value={summary.passed ?? 0} icon={CheckCircle2} accent="emerald" />
        <StatCard label="Failed" value={summary.failed ?? 0} icon={XCircle} accent="rose" />
        <StatCard label="Blocked / Not Run" value={`${summary.blocked ?? 0} / ${summary.not_run ?? 0}`} icon={Clock} accent="amber" />
        <StatCard
          label="Pass % (Executed)"
          value={`${summary.pass_percentage_of_executed ?? 0}%`}
          subtitle={`${summary.executed_tests ?? 0} executed`}
          icon={AlertCircle}
          accent="sky"
        />
      </div>

      {/* Live Pytest Console Output */}
      {pytestResult && (
        <div className="bg-slate-950 text-slate-100 rounded-2xl border border-slate-800 p-5 shadow-lg space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="inline-flex items-center gap-2 text-xs font-semibold text-white">
              <Terminal className="w-4 h-4 text-emerald-400" /> Live Pytest Execution Report
            </span>
            <div className="flex items-center gap-3 text-xs font-mono">
              <span className="text-emerald-400">PASSED: {pytestResult.results.passed}</span>
              <span className="text-rose-400">FAILED: {pytestResult.results.failed}</span>
              <span className="text-slate-400">{pytestResult.duration_ms} ms</span>
            </div>
          </div>
          <pre className="text-[11px] font-mono bg-slate-900 rounded-xl p-3.5 overflow-x-auto text-slate-300 max-h-64 whitespace-pre-wrap">
            {pytestResult.output}
          </pre>
        </div>
      )}

      {/* Filters */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 flex flex-wrap gap-3 shadow-xs">
        <select value={filters.module} onChange={(e) => setFilters({ ...filters, module: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-1.5 text-xs bg-white">
          <option value="all">All Modules</option>
          {modules.map((m) => <option key={m} value={m}>{m}</option>)}
        </select>
        <select value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-1.5 text-xs bg-white">
          <option value="all">All Statuses</option>
          <option value="pass">Pass</option>
          <option value="fail">Fail</option>
          <option value="blocked">Blocked</option>
          <option value="not_run">Not Run</option>
        </select>
        <select value={filters.priority} onChange={(e) => setFilters({ ...filters, priority: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-1.5 text-xs bg-white">
          <option value="all">All Priorities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
      </div>

      {/* Test Cases Table */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Module</th>
                <th className="px-4 py-3">Scenario & Expected</th>
                <th className="px-4 py-3">Priority</th>
                <th className="px-4 py-3">Status</th>
                {isOfficer && <th className="px-4 py-3 text-right">Execute</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {cases.map((tc) => (
                <tr key={tc.id} className="hover:bg-slate-50/70">
                  <td className="px-4 py-3 font-mono font-semibold text-indigo-700 whitespace-nowrap">{tc.case_code}</td>
                  <td className="px-4 py-3 font-medium text-slate-700 whitespace-nowrap">{tc.module}</td>
                  <td className="px-4 py-3 max-w-md">
                    <p className="font-semibold text-slate-900">{tc.scenario}</p>
                    <p className="text-[11px] text-slate-500 mt-0.5">Expected: {tc.expected_result}</p>
                    {tc.actual_result && <p className="text-[11px] text-emerald-700 mt-0.5">Actual: {tc.actual_result}</p>}
                  </td>
                  <td className="px-4 py-3"><StatusBadge status={tc.priority} /></td>
                  <td className="px-4 py-3"><StatusBadge status={tc.status} /></td>
                  {isOfficer && (
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={() => {
                          setExecForm({ status: 'pass', actual_result: '', execution_type: 'manual' })
                          setExecModal(tc)
                        }}
                        className="px-3 py-1.5 rounded-lg bg-indigo-50 text-indigo-700 hover:bg-indigo-100 font-semibold whitespace-nowrap"
                      >
                        Log Run
                      </button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create Test Case Modal */}
      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="Create QA Test Case">
        <form onSubmit={handleCreateCase} className="space-y-3.5">
          <div className="grid sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Module *</label>
              <input required value={newCase.module} onChange={(e) => setNewCase({ ...newCase, module: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Priority</label>
              <select value={newCase.priority} onChange={(e) => setNewCase({ ...newCase, priority: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
                <option value="critical">Critical</option>
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Test Scenario *</label>
            <input required value={newCase.scenario} onChange={(e) => setNewCase({ ...newCase, scenario: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Preconditions</label>
            <input value={newCase.preconditions} onChange={(e) => setNewCase({ ...newCase, preconditions: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Test Steps *</label>
            <textarea required rows={3} value={newCase.test_steps} onChange={(e) => setNewCase({ ...newCase, test_steps: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Expected Result *</label>
            <textarea required rows={2} value={newCase.expected_result} onChange={(e) => setNewCase({ ...newCase, expected_result: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div className="flex justify-end gap-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="px-4 py-2 rounded-xl border border-slate-300 text-sm">Cancel</button>
            <button type="submit" className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium">Create (Not Run)</button>
          </div>
        </form>
      </Modal>

      {/* Log Execution Modal */}
      <Modal open={Boolean(execModal)} onClose={() => setExecModal(null)} title={`Log Test Execution: ${execModal?.case_code || ''}`} subtitle={execModal?.scenario} size="md">
        <form onSubmit={handleExecute} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Status *</label>
              <select value={execForm.status} onChange={(e) => setExecForm({ ...execForm, status: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
                <option value="pass">Pass</option>
                <option value="fail">Fail</option>
                <option value="blocked">Blocked</option>
                <option value="not_run">Not Run</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Execution Type</label>
              <select value={execForm.execution_type} onChange={(e) => setExecForm({ ...execForm, execution_type: e.target.value })} className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
                <option value="manual">Manual</option>
                <option value="automated">Automated</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Actual Result *</label>
            <textarea required rows={3} value={execForm.actual_result} onChange={(e) => setExecForm({ ...execForm, actual_result: e.target.value })} placeholder="Document actual observed output..." className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div className="flex justify-end gap-2">
            <button type="button" onClick={() => setExecModal(null)} className="px-4 py-2 rounded-xl border border-slate-300 text-sm">Cancel</button>
            <button type="submit" className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium">Save Execution</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
