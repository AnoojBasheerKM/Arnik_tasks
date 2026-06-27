import { Link, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import './Layout.css'

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="layout">
      <aside className="sidebar">
        <h1>SaaS Manager</h1>
        <p className="company">{user?.company_name}</p>
        <nav>
          <Link to="/">Dashboard</Link>
          <Link to="/expiring-soon">Expiring Soon</Link>
          <Link to="/plans">Plans</Link>
          <Link to="/users">Users</Link>
          <Link to="/subscriptions">Subscriptions</Link>
          <Link to="/billing">Billing</Link>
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
