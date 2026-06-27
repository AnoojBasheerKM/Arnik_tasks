import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import ProtectedRoute from './components/ProtectedRoute'
import SuperAdminLayout from './components/SuperAdminLayout'
import SuperAdminProtectedRoute from './components/SuperAdminProtectedRoute'
import { AuthProvider } from './context/AuthContext'
import { SuperAdminProvider } from './context/SuperAdminContext'
import BillingPage from './pages/BillingPage'
import DashboardPage from './pages/DashboardPage'
import LoginPage from './pages/LoginPage'
import PlansPage from './pages/PlansPage'
import RegisterPage from './pages/RegisterPage'
import SubscribtionExpiringSoon from './pages/SubscribtionExpiringSoon'
import SubscriptionsPage from './pages/SubscriptionsPage'
import UsersPage from './pages/UsersPage'
import SuperAdminDashboardPage from './pages/superadmin/SuperAdminDashboardPage'
import SuperAdminLoginPage from './pages/superadmin/SuperAdminLoginPage'
import './index.css'

export default function App() {
  return (
    <AuthProvider>
      <SuperAdminProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />

            <Route path="/superadmin/login" element={<SuperAdminLoginPage />} />
            <Route element={<SuperAdminProtectedRoute />}>
              <Route element={<SuperAdminLayout />}>
                <Route path="/superadmin" element={<SuperAdminDashboardPage />} />
              </Route>
            </Route>

            <Route element={<ProtectedRoute />}>
              <Route element={<Layout />}>
                <Route index element={<DashboardPage />} />
                <Route path="plans" element={<PlansPage />} />
                <Route path="users" element={<UsersPage />} />
                <Route path="subscriptions" element={<SubscriptionsPage />} />
                <Route path="billing" element={<BillingPage />} />
                <Route path="expiring-soon" element={<SubscribtionExpiringSoon />} />
              </Route>
            </Route>

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </SuperAdminProvider>
    </AuthProvider>
  )
}
