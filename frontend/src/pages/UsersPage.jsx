import { useEffect, useState } from 'react'
import api from '../api/client'
import { formatApiError } from '../api/errors'

export default function UsersPage() {
  const [users, setUsers] = useState([])
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState('')

  const loadUsers = () => {
    api.get('/users/').then((res) => setUsers(res.data))
  }

  useEffect(() => {
    loadUsers()
  }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/users/', form)
      setForm({ email: '', password: '' })
      loadUsers()
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  return (
    <div>
      <h2>Users</h2>
      <div className="card">
        <h3>Add User</h3>
        <p className="form-hint">New users are added as company members. The owner is set at registration.</p>
        <form onSubmit={handleCreate}>
          <input
            type="email"
            placeholder="Email"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            required
          />
          <input
            type="password"
            placeholder="Password"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            minLength={8}
            required
          />
          {error && <p className="error">{error}</p>}
          <button type="submit">Create User</button>
        </form>
      </div>
      <table>
        <thead>
          <tr>
            <th>Email</th>
            <th>Role</th>
          </tr>
        </thead>
        <tbody>
          {users.map((user) => (
            <tr key={user.id}>
              <td>{user.email}</td>
              <td>{user.role === 'owner' ? 'Owner' : 'User'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
