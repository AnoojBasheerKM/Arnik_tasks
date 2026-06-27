import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { formatApiError } from '../../api/errors'
import superadminApi from '../../api/superadminClient'
import { useSuperAdmin } from '../../context/SuperAdminContext'

export default function SuperAdminLoginPage() {
  const { login } = useSuperAdmin()
  const navigate = useNavigate()
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const { data } = await superadminApi.post('/superadmin/login/', form)
      login(data)
      navigate('/superadmin')
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <h2>Platform Admin</h2>
        <p>Sign in with your Django superuser account</p>
        <form onSubmit={handleSubmit}>
          <input
            placeholder="Username"
            value={form.username}
            onChange={(e) => setForm({ ...form, username: e.target.value })}
            required
          />
          <input
            type="password"
            placeholder="Password"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            required
          />
          {error && <p className="error">{error}</p>}
          <button type="submit">Login</button>
        </form>
        <p>
          <Link to="/login">Company owner login</Link>
        </p>
      </div>
    </div>
  )
}
