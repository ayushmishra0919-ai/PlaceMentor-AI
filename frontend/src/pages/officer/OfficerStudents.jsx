import { useEffect, useState } from 'react'
import { Search, Download, Users } from 'lucide-react'
import api, { downloadAuthenticatedCsv, extractErrorMessage } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import { EmptyState, LoadingState, PageHeader, StatusBadge } from '../../components/UI'

export default function OfficerStudents() {
  const toast = useToast()
  const [students, setStudents] = useState([])
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({ search: '', branch: 'ALL', min_cgpa: '', max_backlogs: '', placement_status: 'all' })

  const loadStudents = async () => {
    setLoading(true)
    try {
      const params = {}
      Object.entries(filters).forEach(([k, v]) => {
        if (v !== '' && v !== 'ALL' && v !== 'all') params[k] = v
      })
      const res = await api.get('/students', { params })
      setStudents(res.data.students || [])
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    const t = setTimeout(loadStudents, 220)
    return () => clearTimeout(t)
  }, [filters])

  const handleExport = async () => {
    try {
      const q = new URLSearchParams({ report_type: 'students' })
      if (filters.branch !== 'ALL') q.set('branch', filters.branch)
      if (filters.placement_status !== 'all') q.set('placement_status', filters.placement_status)
      await downloadAuthenticatedCsv(`/analytics/export/csv?${q.toString()}`, 'placementor_students.csv')
      toast.success('Student directory exported to CSV!')
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Student Directory"
        subtitle="Filter students by branch, CGPA, active backlogs, skills, and placement status."
        actions={
          <button onClick={handleExport} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl border border-slate-300 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50">
            <Download className="w-4 h-4" /> Export CSV
          </button>
        }
      />

      <div className="bg-white rounded-2xl border border-slate-200 p-4 grid sm:grid-cols-2 lg:grid-cols-5 gap-3">
        <div className="relative lg:col-span-2">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
            placeholder="Search name, roll no, email, or skill..."
            className="w-full rounded-xl border border-slate-300 pl-9 pr-3 py-2 text-sm outline-none focus:border-indigo-500"
          />
        </div>
        <select value={filters.branch} onChange={(e) => setFilters({ ...filters, branch: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
          <option value="ALL">All Branches</option>
          {['CSE', 'IT', 'ECE', 'EE', 'ME', 'DS'].map((b) => <option key={b} value={b}>{b}</option>)}
        </select>
        <input
          type="number"
          step="0.1"
          min="0"
          max="10"
          placeholder="Min CGPA"
          value={filters.min_cgpa}
          onChange={(e) => setFilters({ ...filters, min_cgpa: e.target.value })}
          className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
        />
        <select value={filters.placement_status} onChange={(e) => setFilters({ ...filters, placement_status: e.target.value })} className="rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white">
          <option value="all">All Statuses</option>
          <option value="placed">Placed</option>
          <option value="in_process">In Process</option>
          <option value="unplaced">Unplaced</option>
        </select>
      </div>

      {loading ? (
        <LoadingState />
      ) : students.length === 0 ? (
        <EmptyState icon={Users} title="No students match your filters" />
      ) : (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
          <div className="px-5 py-3 bg-slate-50 border-b border-slate-200 text-xs font-medium text-slate-600">
            Showing {students.length} student record(s)
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-slate-50 text-xs uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-5 py-3">Student</th>
                  <th className="px-5 py-3">Branch</th>
                  <th className="px-5 py-3">CGPA</th>
                  <th className="px-5 py-3">Backlogs</th>
                  <th className="px-5 py-3">Skills</th>
                  <th className="px-5 py-3">Placement Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {students.map((s) => (
                  <tr key={s.id} className="hover:bg-slate-50/70">
                    <td className="px-5 py-3">
                      <p className="font-semibold text-slate-900">{s.full_name}</p>
                      <p className="text-xs font-mono text-slate-500">{s.roll_number}</p>
                    </td>
                    <td className="px-5 py-3 text-slate-700">{s.branch} ({s.graduation_year})</td>
                    <td className="px-5 py-3 font-mono font-semibold text-slate-800">{s.cgpa.toFixed(2)}</td>
                    <td className="px-5 py-3 font-mono text-slate-700">{s.active_backlogs}</td>
                    <td className="px-5 py-3">
                      <div className="flex flex-wrap gap-1 max-w-[220px]">
                        {(s.skills || []).slice(0, 3).map((sk) => (
                          <span key={sk.id} className="px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 text-[10px] font-medium">{sk.skill_name}</span>
                        ))}
                        {(s.skills || []).length > 3 && <span className="text-[10px] text-slate-400">+{s.skills.length - 3}</span>}
                      </div>
                    </td>
                    <td className="px-5 py-3">
                      <StatusBadge status={s.placement_status} />
                      {s.placed_package_lpa && (
                        <p className="text-[11px] font-mono text-emerald-700 mt-0.5">{s.placed_package_lpa} LPA</p>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
