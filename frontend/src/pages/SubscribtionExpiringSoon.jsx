import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client'
import './Dashboard.css'

function daysUntil(endDate) {
  const end = new Date(`${endDate}T00:00:00`)
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return Math.ceil((end - today) / (1000 * 60 * 60 * 24))
}

function urgencyClass(days) {
  if (days <= 1) return 'urgency-critical'
  if (days <= 3) return 'urgency-warning'
  return 'urgency-soon'
}

function formatDaysRemaining(days) {
  if (days === 0) return 'Expires today'
  if (days === 1) return '1 day left'
  return `${days} days left`
}

export default function SubscribtionExpiringSoon() {
  const [subscriptions, setSubscriptions] = useState([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const controller = new AbortController()
    api
      .get('/dashboard/expiring-soon/', { signal: controller.signal })
      .then((res) => setSubscriptions(res.data))
      .catch(() => {
        if (!controller.signal.aborted) {
          setError('Failed to load expiring subscriptions')
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      })
    return () => controller.abort()
  }, [])

  if (loading) return <p>Loading expiring subscriptions...</p>
  if (error) return <p className="error">{error}</p>

  return (
    <div>
      <div className="page-header">
        <h2>Subscriptions Expiring Soon</h2>
        <Link to="/" className="back-link">
          Back to Dashboard
        </Link>
      </div>

      <p className="form-hint">
        Active subscriptions ending within the next 7 days.
      </p>

      {subscriptions.length === 0 ? (
        <div className="card">
          <p className="chart-empty">No subscriptions expiring in the next 7 days.</p>
        </div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>User</th>
              <th>Plan</th>
              <th>End Date</th>
              <th>Time Remaining</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {subscriptions.map((sub) => {
              const days = daysUntil(sub.end_date)
              return (
                <tr key={sub.id}>
                  <td>{sub.user_email}</td>
                  <td>{sub.plan_name}</td>
                  <td>{sub.end_date}</td>
                  <td>
                    <span className={`expiry-badge ${urgencyClass(days)}`}>
                      {formatDaysRemaining(days)}
                    </span>
                  </td>
                  <td>{sub.status}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      )}
    </div>
  )
}

export { daysUntil, formatDaysRemaining, urgencyClass }
// # nickylobo1@.com