import { Link, Outlet, useNavigate } from 'react-router-dom'
import { useSuperAdmin } from '../context/SuperAdminContext'

export default function SuperAdminLayout() {
  const { admin, logout } = useSuperAdmin()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/superadmin/login')
  }

  return (
    <div className="layout">
      <aside className="sidebar" style={{ background: '#0f172a' }}>
        <h1>Platform Admin</h1>
        <p className="company">{admin?.username}</p>
        <nav>
          <Link to="/superadmin">Companies</Link>
        </nav>
        <button type="button" className="logout" onClick={handleLogout}>
          Logout
        </button>
      </aside>
      <main className="content">
        <Outlet />
      </main>
    </div>
  )
}
