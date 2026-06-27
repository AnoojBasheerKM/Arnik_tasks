import { useEffect, useState } from 'react'
import api from '../api/client'
import { formatApiError } from '../api/errors'

export default function PlansPage() {
  const [plans, setPlans] = useState([])
  const [form, setForm] = useState({ name: '', price: '', billing_interval: 'monthly' })
  const [error, setError] = useState('')

  const loadPlans = () => {
    api.get('/plans/').then((res) => setPlans(res.data))
  }

  useEffect(() => {
    loadPlans()
  }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    setError('')
    if (!form.name.trim()) {
      setError('name: Plan name is required.')
      return
    }
    if (!form.price || Number(form.price) <= 0) {
      setError('price: Price must be greater than zero.')
      return
    }
    try {
      await api.post('/plans/', { ...form, price: Number(form.price) })
      setForm({ name: '', price: '', billing_interval: 'monthly' })
      loadPlans()
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  const handleDelete = async (id) => {
    try {
      await api.delete(`/plans/${id}/`)
      loadPlans()
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  return (
    <div>
      <h2>Plans</h2>
      <div className="card">
        <h3>Create Plan</h3>
        <form onSubmit={handleCreate}>
          <input
            placeholder="Plan name"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            required
          />
          <input
            type="number"
            step="0.01"
            min="0.01"
            placeholder="Price"
            value={form.price}
            onChange={(e) => setForm({ ...form, price: e.target.value })}
            required
          />
          <select
            value={form.billing_interval}
            onChange={(e) => setForm({ ...form, billing_interval: e.target.value })}
          >
            <option value="monthly">Monthly</option>
          </select>
          {error && <p className="error">{error}</p>}
          <button type="submit">Create Plan</button>
        </form>
      </div>
      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Price</th>
            <th>Interval</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {plans.map((plan) => (
            <tr key={plan.id}>
              <td>{plan.name}</td>
              <td>${plan.price}</td>
              <td>{plan.billing_interval}</td>
              <td>
                <button type="button" className="danger" onClick={() => handleDelete(plan.id)}>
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
