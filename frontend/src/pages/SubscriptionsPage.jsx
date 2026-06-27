import { useEffect, useState } from 'react'
import api from '../api/client'
import { formatApiError } from '../api/errors'

export default function SubscriptionsPage() {
  const [subscriptions, setSubscriptions] = useState([])
  const [users, setUsers] = useState([])
  const [plans, setPlans] = useState([])
  const [form, setForm] = useState({
    user_id: '',
    plan_id: '',
    start_date: '',
    end_date: '',
  })
  const [error, setError] = useState('')

  const loadData = () => {
    api.get('/subscriptions/').then((res) => setSubscriptions(res.data))
    api.get('/users/').then((res) => setUsers(res.data))
    api.get('/plans/').then((res) => setPlans(res.data))
  }

  useEffect(() => {
    loadData()
  }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    setError('')
    if (!form.user_id || !form.plan_id || !form.start_date || !form.end_date) {
      setError('All fields are required.')
      return
    }
    if (form.end_date <= form.start_date) {
      setError('end_date: End date must be after start date.')
      return
    }
    try {
      await api.post('/subscriptions/', {
        ...form,
        user_id: Number(form.user_id),
        plan_id: Number(form.plan_id),
      })
      setForm({ user_id: '', plan_id: '', start_date: '', end_date: '' })
      loadData()
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  return (
    <div>
      <h2>Subscriptions</h2>
      <div className="card">
        <h3>Assign Plan</h3>
        <form onSubmit={handleCreate}>
          <select
            value={form.user_id}
            onChange={(e) => setForm({ ...form, user_id: e.target.value })}
            required
          >
            <option value="">Select user</option>
            {users.map((u) => (
              <option key={u.id} value={u.id}>
                {u.email}
              </option>
            ))}
          </select>
          <select
            value={form.plan_id}
            onChange={(e) => setForm({ ...form, plan_id: e.target.value })}
            required
          >
            <option value="">Select plan</option>
            {plans.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} (${p.price})
              </option>
            ))}
          </select>
          <input
            type="date"
            value={form.start_date}
            onChange={(e) => setForm({ ...form, start_date: e.target.value })}
            required
          />
          <input
            type="date"
            value={form.end_date}
            onChange={(e) => setForm({ ...form, end_date: e.target.value })}
            required
          />
          {error && <p className="error">{error}</p>}
          <button type="submit">Assign</button>
        </form>
      </div>
      <table>
        <thead>
          <tr>
            <th>User</th>
            <th>Plan</th>
            <th>Status</th>
            <th>Start</th>
            <th>End</th>
          </tr>
        </thead>
        <tbody>
          {subscriptions.map((sub) => (
            <tr key={sub.id}>
              <td>{sub.user_email}</td>
              <td>{sub.plan_name}</td>
              <td>{sub.status}</td>
              <td>{sub.start_date}</td>
              <td>{sub.end_date}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
