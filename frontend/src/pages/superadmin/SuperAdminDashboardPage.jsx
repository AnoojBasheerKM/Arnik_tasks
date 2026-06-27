import { useEffect, useState } from 'react'
import { formatApiError } from '../../api/errors'
import superadminApi from '../../api/superadminClient'

export default function SuperAdminDashboardPage() {
  const [data, setData] = useState(null)
  const [form, setForm] = useState({ name: '', owner_email: '', owner_password: '' })
  const [error, setError] = useState('')
  const [msg, setMsg] = useState('')

  const load = () => {
    superadminApi.get('/superadmin/dashboard/').then((res) => setData(res.data))
  }

  useEffect(() => {
    load()
  }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    setError('')
    setMsg('')
    const body = { name: form.name }
    if (form.owner_email) body.owner_email = form.owner_email
    if (form.owner_password) body.owner_password = form.owner_password
    try {
      await superadminApi.post('/superadmin/companies/', body)
      setForm({ name: '', owner_email: '', owner_password: '' })
      setMsg('Company created.')
      load()
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  const handleDelete = async (id, name) => {
    if (!window.confirm(`Delete "${name}" and its database?`)) return
    setError('')
    try {
      await superadminApi.delete(`/superadmin/companies/${id}/`)
      setMsg(`Deleted ${name}.`)
      load()
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  if (!data) return <p>Loading...</p>

  return (
    <div>
      <h2>Platform Dashboard</h2>
      <div className="grid">
        <div className="card">
          <div className="stat-value">{data.total_companies}</div>
          <div className="stat-label">Total Companies</div>
        </div>
      </div>

      <div className="card">
        <h3>Create Company</h3>
        <form onSubmit={handleCreate}>
          <input
            placeholder="Company name"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            required
          />
          <input
            type="email"
            placeholder="Owner email (optional)"
            value={form.owner_email}
            onChange={(e) => setForm({ ...form, owner_email: e.target.value })}
          />
          <input
            type="password"
            placeholder="Owner password (optional)"
            value={form.owner_password}
            onChange={(e) => setForm({ ...form, owner_password: e.target.value })}
            minLength={8}
          />
          {error && <p className="error">{error}</p>}
          {msg && <p style={{ color: '#166534' }}>{msg}</p>}
          <button type="submit">Create</button>
        </form>
      </div>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Database</th>
            <th>Created</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {data.companies.map((c) => (
            <tr key={c.id}>
              <td>{c.id}</td>
              <td>{c.name}</td>
              <td>{c.db_name}</td>
              <td>{new Date(c.created_at).toLocaleDateString()}</td>
              <td>
                <button type="button" className="danger" onClick={() => handleDelete(c.id, c.name)}>
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
