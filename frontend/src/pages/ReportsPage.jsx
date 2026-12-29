import { useEffect, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { api } from '../api/client'
import { LoadError, ReportsSkeleton } from '../components/loaders/Loaders.jsx'

const COLORS = ['#0052ff', '#0f1f3f', '#3b7ddd', '#94a3b8', '#22c55e', '#f59e0b']

function pct(n, d) {
  if (!d) return 0
  return Math.round((n / d) * 100)
}

export default function ReportsPage() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  const load = () => {
    setError('')
    api('/api/reports')
      .then(setData)
      .catch((err) => setError(err.message || 'Could not load reports'))
  }

  useEffect(() => {
    load()
  }, [])

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div>
        <p className="text-[11px] font-bold tracking-[0.18em] text-primary uppercase">Analytics</p>
        <h1 className="mt-1 font-serif text-3xl text-navy">Reports</h1>
        <p className="mt-2 text-sm text-slate-500">Translation coverage and inbound activity. Live site traffic will plug in later.</p>
      </div>

      {!data ? (error ? <LoadError message={error} onRetry={load} /> : <ReportsSkeleton />) : (
      <>
      <div className="grid lg:grid-cols-2 gap-4">
        <section className="stat-card">
          <h2 className="font-semibold text-navy mb-4">Submissions over time</h2>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.forms_by_day}>
                <CartesianGrid strokeDasharray="3 3" stroke="#eef2f8" />
                <XAxis dataKey="day" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="c" fill="#0052ff" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="stat-card">
          <h2 className="font-semibold text-navy mb-4">Forms by type</h2>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={data.forms_by_type} dataKey="value" nameKey="name" innerRadius={50} outerRadius={80}>
                  {data.forms_by_type.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      <section>
        <h2 className="font-semibold text-navy mb-4">Page translation coverage</h2>
        <div className="records-card">
          <div className="records-scroll">
            <table className="records" style={{ minWidth: 560 }}>
              <thead>
                <tr>
                  <th>Page</th>
                  <th>EN</th>
                  <th>RU</th>
                </tr>
              </thead>
              <tbody>
                {data.page_coverage.map((row) => (
                  <tr key={row.id} style={{ cursor: 'default' }}>
                    <td>
                      <div className="records-stack">
                        <span className="records-name">{row.title}</span>
                        <span className="records-sub">{row.path}</span>
                      </div>
                    </td>
                    <td>{pct(row.en_filled, row.fields)}%</td>
                    <td>{pct(row.ru_filled, row.fields)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>
      </>
      )}
    </div>
  )
}
