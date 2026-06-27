import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import api from '../api/client'
import {
  daysUntil,
  formatDaysRemaining,
  urgencyClass,
} from './SubscribtionExpiringSoon'
import './Dashboard.css'

const STATUS_COLORS = {
  active: '#22c55e',
  expired: '#f59e0b',
  cancelled: '#94a3b8',
}

const PIE_COLORS = ['#2563eb', '#7c3aed', '#06b6d4', '#f97316', '#ec4899', '#14b8a6']

function EmptyChart({ message }) {
  return <p className="chart-empty">{message}</p>
}

export default function DashboardPage() {
  const [data, setData] = useState(null)
  const [expiringSoon, setExpiringSoon] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    const config = { signal: controller.signal }

    Promise.all([
      api.get('/dashboard/', config),
      api.get('/dashboard/expiring-soon/', config),
    ])
      .then(([dashboardRes, expiringRes]) => {
        setData(dashboardRes.data)
        setExpiringSoon(expiringRes.data)
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setError('Failed to load dashboard')
        }
      })
    return () => controller.abort()
  }, [])

  if (error) return <p className="error">{error}</p>
  if (!data) return <p>Loading analytics...</p>

  const planChartData = data.plan_distribution.map((row) => ({
    name: row.plan_name,
    subscribers: row.count,
  }))

  const statusChartData = data.subscription_status.map((row) => ({
    name: row.status.charAt(0).toUpperCase() + row.status.slice(1),
    value: row.count,
    status: row.status,
  }))

  return (
    <div className="dashboard">
      <h2>Dashboard</h2>

      <div className="grid">
        <div className="card stat-card">
          <div className="stat-value">{data.total_users}</div>
          <div className="stat-label">Total Users</div>
        </div>
        <div className="card stat-card">
          <div className="stat-value">{data.active_subscriptions}</div>
          <div className="stat-label">Active Subscriptions</div>
        </div>
        <div className="card stat-card">
          <div className="stat-value">{data.expired_subscriptions}</div>
          <div className="stat-label">Expired Subscriptions</div>
        </div>
        <div className="card stat-card">
          <div className="stat-value">${data.total_revenue}</div>
          <div className="stat-label">Total Revenue</div>
        </div>
        <Link to="/expiring-soon" className="card stat-card stat-card-link">
          <div className="stat-value stat-value-warning">{expiringSoon.length}</div>
          <div className="stat-label">Expiring Soon (7 days)</div>
        </Link>
      </div>

      {expiringSoon.length > 0 && (
        <div className="card expiring-preview">
          <div className="expiring-preview-header">
            <h3>Subscriptions Expiring Soon</h3>
            <Link to="/expiring-soon">View all</Link>
          </div>
          <table>
            <thead>
              <tr>
                <th>User</th>
                <th>Plan</th>
                <th>End Date</th>
                <th>Time Remaining</th>
              </tr>
            </thead>
            <tbody>
              {expiringSoon.slice(0, 5).map((sub) => {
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
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}

      <div className="chart-grid">
        <div className="card chart-card">
          <h3>Revenue Trend</h3>
          {data.revenue_trend.length === 0 ? (
            <EmptyChart message="No billing revenue recorded yet." />
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={data.revenue_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `$${v}`} />
                <Tooltip formatter={(value) => [`$${Number(value).toFixed(2)}`, 'Revenue']} />
                <Line
                  type="monotone"
                  dataKey="revenue"
                  stroke="#2563eb"
                  strokeWidth={2}
                  dot={{ r: 4 }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="card chart-card">
          <h3>Subscription Status</h3>
          {statusChartData.length === 0 ? (
            <EmptyChart message="No subscriptions yet." />
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={statusChartData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={55}
                  outerRadius={95}
                  paddingAngle={3}
                  label={({ name, value }) => `${name}: ${value}`}
                >
                  {statusChartData.map((entry) => (
                    <Cell
                      key={entry.status}
                      fill={STATUS_COLORS[entry.status] || '#64748b'}
                    />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="card chart-card">
          <h3>Plan Distribution</h3>
          {planChartData.length === 0 ? (
            <EmptyChart message="No active subscriptions by plan." />
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={planChartData} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="subscribers" radius={[6, 6, 0, 0]}>
                  {planChartData.map((_, index) => (
                    <Cell key={index} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="card chart-card">
          <h3>Billing Activity (Last 7 Days)</h3>
          {data.billing_activity.length === 0 ? (
            <EmptyChart message="No billing activity in the last 7 days." />
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={data.billing_activity}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis
                  dataKey="date"
                  tick={{ fontSize: 11 }}
                  tickFormatter={(v) => v.slice(5)}
                />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip labelFormatter={(v) => `Date: ${v}`} />
                <Legend />
                <Bar dataKey="success" name="Billed" fill="#22c55e" radius={[4, 4, 0, 0]} />
                <Bar dataKey="skipped" name="Already collected" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>
    </div>
  )
}
