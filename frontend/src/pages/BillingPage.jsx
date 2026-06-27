import { useEffect, useState } from 'react'
import api from '../api/client'

export default function BillingPage() {
  const [logs, setLogs] = useState([])
  const [summary, setSummary] = useState(null)
  const [error, setError] = useState('')

  const loadLogs = () => {
    api.get('/billing/logs/').then((res) => setLogs(res.data))
  }

  useEffect(() => {
    loadLogs()
  }, [])

  const runCycle = async () => {
    setError('')
    setSummary(null)
    try {
      const { data } = await api.post('/billing/run-cycle/')
      setSummary(data)
      if (data.billed > 0) {
        loadLogs()
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Billing cycle failed')
    }
  }

  return (
    <div>
      <h2>Billing</h2>
      <div className="card">
        <p className="form-hint">
          Runs once per day per subscription. Re-running only reports what was already collected —
          no duplicate charges.
        </p>
        <button type="button" onClick={runCycle}>
          Run Billing Cycle
        </button>
        {summary && (
          <div className="billing-summary">
            <span className="billing-tag billed">Billed: {summary.billed}</span>
            <span className="billing-tag collected">
              Already collected: {summary.already_collected}
            </span>
            <span className="billing-tag expired">Expired: {summary.expired}</span>
          </div>
        )}
        {error && <p className="error">{error}</p>}
      </div>
      <h3>Collection History</h3>
      {logs.length === 0 ? (
        <p className="form-hint">No successful collections yet.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Subscription</th>
              <th>Plan</th>
              <th>Amount</th>
              <th>Status</th>
              <th>Collected at</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log) => (
              <tr key={log.id}>
                <td>{log.subscription_id}</td>
                <td>{log.plan_name}</td>
                <td>${log.amount}</td>
                <td>
                  <span className="status-pill success">Collected</span>
                </td>
                <td>{new Date(log.timestamp).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
