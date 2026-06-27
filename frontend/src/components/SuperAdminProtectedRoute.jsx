import { Navigate, Outlet } from 'react-router-dom'
import { useSuperAdmin } from '../context/SuperAdminContext'

export default function SuperAdminProtectedRoute() {
  const { admin } = useSuperAdmin()
  if (!admin) return <Navigate to="/superadmin/login" replace />
  return <Outlet />
}
