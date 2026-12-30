import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import { ToastProvider } from './context/ToastContext'
import DashboardLayout from './layouts/DashboardLayout'
import LandingPage from './pages/LandingPage'
import { ForgotPasswordPage, LoginPage, RegisterPage, ResetPasswordPage } from './pages/AuthPages'
import StudentDashboard from './pages/student/StudentDashboard'
import StudentProfile from './pages/student/StudentProfile'
import StudentDrives from './pages/student/StudentDrives'
import StudentApplications from './pages/student/StudentApplications'
import OfficerDashboard from './pages/officer/OfficerDashboard'
import OfficerCompanies from './pages/officer/OfficerCompanies'
import OfficerDrives from './pages/officer/OfficerDrives'
import OfficerStudents from './pages/officer/OfficerStudents'
import OfficerApplications from './pages/officer/OfficerApplications'
import AIStudioPage from './pages/AIStudioPage'
import AnalyticsPage from './pages/AnalyticsPage'
import QADashboardPage from './pages/QADashboardPage'
import { LoadingState } from './components/UI'

function ProtectedRoute({ allowedRoles, children }) {
  const { user, loading } = useAuth()
  if (loading) return <LoadingState label="Verifying session..." />
  if (!user) return <Navigate to="/login" replace />
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to={user.role === 'officer' ? '/officer' : '/student'} replace />
  }
  return children
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/reset-password" element={<ResetPasswordPage />} />

      {/* Student Portal */}
      <Route
        path="/student"
        element={
          <ProtectedRoute allowedRoles={['student']}>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<StudentDashboard />} />
        <Route path="profile" element={<StudentProfile />} />
        <Route path="drives" element={<StudentDrives />} />
        <Route path="applications" element={<StudentApplications />} />
      </Route>

      {/* Officer Portal */}
      <Route
        path="/officer"
        element={
          <ProtectedRoute allowedRoles={['officer']}>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<OfficerDashboard />} />
        <Route path="companies" element={<OfficerCompanies />} />
        <Route path="drives" element={<OfficerDrives />} />
        <Route path="students" element={<OfficerStudents />} />
        <Route path="applications" element={<OfficerApplications />} />
      </Route>

      {/* Shared AI, Analytics & QA Area */}
      <Route
        element={
          <ProtectedRoute allowedRoles={['student', 'officer']}>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/ai" element={<AIStudioPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
        <Route path="/qa" element={<QADashboardPage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <ToastProvider>
        <AuthProvider>
          <AppRoutes />
        </AuthProvider>
      </ToastProvider>
    </BrowserRouter>
  )
}
