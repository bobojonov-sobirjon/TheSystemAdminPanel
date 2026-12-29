import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  Bell,
  Briefcase,
  CalendarDays,
  CheckCircle2,
  ChevronDown,
  ClipboardList,
  Download,
  FileText,
  Handshake,
  Inbox,
  Mail,
  MessageCircle,
  Newspaper,
  PhoneCall,
  Plus,
  Search,
  Shield,
  Sparkles,
  UserRound,
  Users,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { api } from '../api/client'
import { DashboardSkeleton } from '../components/loaders/Loaders.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import { useChatNotify } from '../context/ChatNotifyContext.jsx'
import { calcRoomUnread } from '../lib/chatNotify'
import { formTypeById, formatRecordId, sourcePage, splitDateTime } from '../constants/forms'

const METRIC_ICONS = {
  apply: Users,
  hire: Briefcase,
  partner: Handshake,
  book_call: PhoneCall,
  contact: Mail,
  newsletter: Newspaper,
}

const STATUS_COLORS = {
  new: '#0052ff',
  read: '#94a3b8',
  pending: '#38bdf8',
  done: '#22c55e',
}

const PIPELINE_COLORS = ['#0052ff', '#38bdf8', '#818cf8', '#22c55e', '#f43f5e']

function pctDelta(value) {
  const n = Number(value) || 0
  const up = n >= 0
  return (
    <span className={`inline-flex items-center gap-0.5 text-[11px] font-semibold ${up ? 'text-emerald-600' : 'text-rose-500'}`}>
      {up ? <ArrowUpRight className="w-3.5 h-3.5" /> : <ArrowDownRight className="w-3.5 h-3.5" />}
      {Math.abs(n)}%
    </span>
  )
}

function relativeTime(iso) {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return '—'
  const diff = Date.now() - date.getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return 'just now'
  if (mins < 60) return `${mins}m ago`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h ago`
  const days = Math.floor(hours / 24)
  return `${days}d ago`
}

function statusLabel(status) {
  if (status === 'new') return 'New'
  if (status === 'read') return 'In Review'
  return status || '—'
}

function buildFormsByDay(apiDays, recentForms) {
  if (Array.isArray(apiDays) && apiDays.length) return apiDays
  const counts = {}
  for (const row of recentForms || []) {
    const key = String(row.created_at || '').slice(0, 10)
    if (!key) continue
    counts[key] = (counts[key] || 0) + 1
  }
  const start = new Date()
  start.setHours(0, 0, 0, 0)
  start.setDate(start.getDate() - 6)
  return Array.from({ length: 7 }, (_, i) => {
    const day = new Date(start)
    day.setDate(start.getDate() + i)
    const key = day.toISOString().slice(0, 10)
    return {
      day: key,
      label: day.toLocaleDateString('en-US', { weekday: 'short' }),
      c: counts[key] || 0,
    }
  })
}

function buildPipeline(data) {
  const rows = data?.forms_by_status
  if (Array.isArray(rows) && rows.length) {
    const total = data.forms_total || rows.reduce((n, r) => n + (r.value || 0), 0) || 1
    return rows.map((row, i) => ({
      name: statusLabel(row.name),
      value: row.value,
      pct: Math.round((row.value / total) * 100),
      color: PIPELINE_COLORS[i % PIPELINE_COLORS.length],
    }))
  }
  const total = Number(data?.forms_total) || 0
  if (!total) return []
  const neu = Number(data?.forms_new) || 0
  const rest = Math.max(total - neu, 0)
  return [
    neu ? { name: 'New', value: neu, pct: Math.round((neu / total) * 100), color: PIPELINE_COLORS[0] } : null,
    rest ? { name: 'In Review', value: rest, pct: Math.round((rest / total) * 100), color: PIPELINE_COLORS[1] } : null,
  ].filter(Boolean)
}

function buildCompliance(data) {
  if (data?.compliance_pct != null) return Number(data.compliance_pct) || 0
  const rows = data?.completeness || []
  let published = 0
  let total = 0
  for (const row of rows) {
    if (!row.is_enabled) continue
    total += Number(row.total) || 0
    published += Number(row.published) || 0
  }
  return total ? Math.round((published / total) * 100) : 0
}

export default function DashboardPage() {
  const { user } = useAuth()
  const { waiting, items: chatItems, reads, viewingId } = useChatNotify()
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')
  const [notifyOpen, setNotifyOpen] = useState(false)
  const [quickOpen, setQuickOpen] = useState(false)
  const notifyRef = useRef(null)

  useEffect(() => {
    let cancelled = false
    const load = () => {
      api('/api/dashboard')
        .then((payload) => {
          if (cancelled) return
          setError('')
          setData(payload)
        })
        .catch((e) => {
          if (!cancelled) setError(e.message)
        })
    }
    load()
    const timer = window.setInterval(load, 15000)
    const onFocus = () => load()
    window.addEventListener('focus', onFocus)
    return () => {
      cancelled = true
      window.clearInterval(timer)
      window.removeEventListener('focus', onFocus)
    }
  }, [])

  useEffect(() => {
    const onDoc = (event) => {
      if (!notifyRef.current?.contains(event.target)) setNotifyOpen(false)
    }
    document.addEventListener('pointerdown', onDoc)
    return () => document.removeEventListener('pointerdown', onDoc)
  }, [])

  const recentForms = data?.recent_forms || []

  const pipeline = useMemo(() => (data ? buildPipeline(data) : []), [data])

  const formsByDay = useMemo(
    () => buildFormsByDay(data?.forms_by_day, recentForms),
    [data, recentForms],
  )

  const filteredRows = useMemo(() => {
    if (!data) return []
    const q = query.trim().toLowerCase()
    if (!q) return recentForms
    return recentForms.filter((row) => {
      const hay = [
        row.full_name,
        row.email,
        row.company,
        row.form_type,
        formatRecordId(row),
      ]
        .join(' ')
        .toLowerCase()
      return hay.includes(q)
    })
  }, [data, query, recentForms])

  const agenda = useMemo(() => {
    const start = new Date()
    start.setHours(0, 0, 0, 0)
    return Array.from({ length: 7 }, (_, i) => {
      const day = new Date(start)
      day.setDate(start.getDate() + i)
      const items = recentForms
        .filter((row) => String(row.created_at || '').slice(0, 10) === day.toISOString().slice(0, 10))
        .slice(0, 2)
      return {
        key: day.toISOString().slice(0, 10),
        label: day.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }),
        items,
      }
    })
  }, [recentForms])

  const notifications = useMemo(() => {
    const list = []

    for (const room of chatItems || []) {
      const unread = calcRoomUnread(room, reads, viewingId)
      if (!unread) continue
      const name = room.visitor_name && room.visitor_name !== 'Visitor'
        ? room.visitor_name
        : `Guest ${(room.visitor_token || '').slice(-4).toUpperCase() || room.id}`
      list.push({
        id: `chat-${room.id}`,
        kind: 'chat',
        title: 'New chat message',
        detail: `${name}: ${room.last_message || `${unread} unread`}`,
        created_at: room.updated_at || room.last_message_at || new Date().toISOString(),
        to: '/chat',
      })
    }

    const formNotifs = (data?.notifications || []).filter((item) => item.kind !== 'chat')
    if (formNotifs.length) {
      list.push(...formNotifs)
    } else {
      for (const row of recentForms) {
        if (row.status !== 'new') continue
        list.push({
          id: `form-${row.id}`,
          kind: 'form',
          title: `New ${formTypeById(row.form_type)?.label || row.form_type}`,
          detail: row.full_name || row.email || 'Untitled',
          created_at: row.created_at,
          to: `/forms/${row.form_type}/${row.id}`,
        })
      }
    }

    return list
  }, [chatItems, reads, viewingId, data, recentForms])

  const notifyCount = (Number(waiting) || 0) + (Number(data?.forms_new) || 0)

  if (error && !data) return <p className="text-red-600">{error}</p>
  if (!data) return <DashboardSkeleton />

  const metrics = data.metrics || []
  const recentActivity = data.recent_activity || []
  const tasks = data.tasks?.length
    ? data.tasks
    : (data.forms_new
      ? [{ id: 'forms-new', label: 'New form submissions', count: data.forms_new, to: '/forms/hire' }]
      : [])
  const taskTotal = tasks.reduce((n, t) => n + (t.count || 0), 0)
  const compliance = buildCompliance(data)
  const chartMax = Math.max(1, ...formsByDay.map((d) => Number(d.c) || 0))

  const onSearch = (event) => {
    event.preventDefault()
    const q = query.trim()
    if (!q) return
    navigate(`/forms/hire?q=${encodeURIComponent(q)}`)
  }

  return (
    <div className="dash max-w-[1400px] mx-auto space-y-5 pb-8">
      {/* Top bar */}
      <header className="dash-topbar">
        <form onSubmit={onSearch} className="dash-search">
          <Search className="w-4 h-4 text-slate-400 shrink-0" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search submissions by name, email, or ID…"
            aria-label="Search submissions"
            title="Press Enter — searches form submissions by name, email, company, or ID"
          />
        </form>

        <div className="dash-topbar__right">
          <div className="relative" ref={notifyRef}>
            <button
              type="button"
              className="dash-icon-btn"
              aria-label="Notifications"
              onClick={() => setNotifyOpen((v) => !v)}
            >
              <Bell className="w-4.5 h-4.5" />
              {notifyCount > 0 ? <span className="dash-icon-btn__dot" /> : null}
            </button>
            {notifyOpen ? (
              <div className="dash-notify">
                <div className="dash-notify__head">
                  <p className="font-semibold text-navy text-sm">Notifications</p>
                  <span className="text-[11px] text-slate-400">{notifyCount} new</span>
                </div>
                <div className="dash-notify__list">
                  {notifications.length ? (
                    notifications.map((item) => (
                      <Link
                        key={item.id}
                        to={item.to}
                        className="dash-notify__item"
                        onClick={() => setNotifyOpen(false)}
                      >
                        <span className={`dash-notify__icon ${item.kind === 'chat' ? 'is-chat' : 'is-form'}`}>
                          {item.kind === 'chat' ? <MessageCircle className="w-3.5 h-3.5" /> : <Inbox className="w-3.5 h-3.5" />}
                        </span>
                        <span className="min-w-0 flex-1">
                          <span className="block text-[13px] font-semibold text-navy truncate">{item.title}</span>
                          <span className="block text-[11px] text-slate-500 truncate">{item.detail}</span>
                        </span>
                        <span className="text-[10px] text-slate-400 shrink-0">{relativeTime(item.created_at)}</span>
                      </Link>
                    ))
                  ) : (
                    <p className="px-3 py-6 text-center text-xs text-slate-400">You&apos;re all caught up.</p>
                  )}
                </div>
              </div>
            ) : null}
          </div>

          <div className="dash-icon-btn" title="Workspace secure">
            <Shield className="w-4.5 h-4.5" />
          </div>

          <div className="dash-user">
            <div className="dash-user__avatar">{(user?.full_name || 'A').slice(0, 1)}</div>
            <div className="min-w-0">
              <p className="truncate text-[13px] font-semibold text-navy">{user?.full_name || 'Admin'}</p>
              <p className="truncate text-[11px] text-slate-400 capitalize">{user?.role || 'Admin'}</p>
            </div>
          </div>
        </div>
      </header>
      <p className="text-[11px] text-slate-400 -mt-2">
        Search checks submissions (name, email, company, form type, and TS-ID) and opens results in Submissions.
      </p>

      {/* Title row */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="font-serif text-[2rem] leading-tight text-navy">Admin Dashboard</h1>
          <p className="mt-1 text-sm text-slate-500">Welcome back! Here&apos;s what&apos;s happening across THE SYSTEM.</p>
        </div>
        <div className="flex items-center gap-2">
          <Link to="/reports" className="btn-ghost !h-10 !px-4">
            <Download className="w-4 h-4" />
            Export Report
          </Link>
          <div className="relative">
            <button
              type="button"
              className="btn-primary !h-10"
              onClick={() => setQuickOpen((v) => !v)}
            >
              <Plus className="w-4 h-4" />
              Quick Action
              <ChevronDown className="w-3.5 h-3.5 opacity-80" />
            </button>
            {quickOpen ? (
              <div className="dash-menu">
                <Link to="/forms/apply" onClick={() => setQuickOpen(false)}>Review applications</Link>
                <Link to="/forms/hire" onClick={() => setQuickOpen(false)}>Hiring requests</Link>
                <Link to="/chat" onClick={() => setQuickOpen(false)}>Open live chat</Link>
                <Link to="/pages" onClick={() => setQuickOpen(false)}>Edit CMS pages</Link>
              </div>
            ) : null}
          </div>
        </div>
      </div>

      {/* Metric cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
        {metrics.length ? metrics.map((metric) => {
          const Icon = METRIC_ICONS[metric.id] || ClipboardList
          return (
            <Link key={metric.id} to={metric.to} className="dash-metric">
              <div className="flex items-start justify-between gap-2">
                <span className="dash-metric__icon"><Icon className="w-4 h-4" /></span>
                {metric.new > 0 ? <span className="dash-metric__badge">{metric.new}</span> : null}
              </div>
              <p className="mt-3 text-[11px] font-medium text-slate-500 leading-snug">{metric.label}</p>
              <p className="mt-1 text-2xl font-semibold text-navy tracking-tight">{Number(metric.value || 0).toLocaleString()}</p>
              <div className="mt-2 flex items-center gap-1.5">
                {pctDelta(metric.delta_pct)}
                <span className="text-[10px] text-slate-400">vs last 7 days</span>
              </div>
            </Link>
          )
        }) : (
          <>
            {[
              { label: 'Site pages', value: data.pages, to: '/pages' },
              { label: 'Form fields', value: data.fields, to: '/pages' },
              { label: 'New forms', value: data.forms_new, to: '/forms/hire' },
              { label: 'Open chats', value: data.chats_open, to: '/chat' },
              { label: 'Total forms', value: data.forms_total, to: '/forms/hire' },
              { label: 'Unpublished', value: data.unpublished, to: '/pages' },
            ].map((metric) => (
              <Link key={metric.label} to={metric.to} className="dash-metric">
                <div className="flex items-start justify-between gap-2">
                  <span className="dash-metric__icon"><ClipboardList className="w-4 h-4" /></span>
                </div>
                <p className="mt-3 text-[11px] font-medium text-slate-500 leading-snug">{metric.label}</p>
                <p className="mt-1 text-2xl font-semibold text-navy tracking-tight">{Number(metric.value || 0).toLocaleString()}</p>
              </Link>
            ))}
          </>
        )}
      </div>

      {/* Charts + activity */}
      <div className="grid xl:grid-cols-12 gap-4">
        <section className="stat-card xl:col-span-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-navy">Submissions Overview</h2>
            <span className="text-[11px] font-medium text-slate-400 bg-slate-100 rounded-lg px-2 py-1">This Week</span>
          </div>
          <div className="h-56 min-w-0">
            <ResponsiveContainer width="100%" height="100%" minWidth={0}>
              <AreaChart data={formsByDay} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="dashArea" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#0052ff" stopOpacity={0.25} />
                    <stop offset="100%" stopColor="#0052ff" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#94a3b8' }} axisLine={false} tickLine={false} />
                <YAxis
                  allowDecimals={false}
                  domain={[0, chartMax]}
                  tick={{ fontSize: 11, fill: '#94a3b8' }}
                  axisLine={false}
                  tickLine={false}
                  width={28}
                />
                <Tooltip />
                <Area type="monotone" dataKey="c" stroke="#0052ff" strokeWidth={2.5} fill="url(#dashArea)" dot={{ r: 4, fill: '#0052ff', stroke: '#fff', strokeWidth: 2 }} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="stat-card xl:col-span-4">
          <h2 className="font-semibold text-navy mb-3">Pipeline Breakdown</h2>
          <div className="flex items-center gap-4">
            <div className="h-44 w-44 shrink-0">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={pipeline.length ? pipeline : [{ name: 'Empty', value: 1 }]} dataKey="value" innerRadius={48} outerRadius={72} paddingAngle={3}>
                    {(pipeline.length ? pipeline : [{ color: '#e2e8f0' }]).map((entry, i) => (
                      <Cell key={entry.name || i} fill={entry.color || '#e2e8f0'} />
                    ))}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="space-y-2.5 min-w-0 flex-1">
              {pipeline.length ? pipeline.map((row) => (
                <div key={row.name} className="flex items-center justify-between gap-2 text-[12px]">
                  <span className="inline-flex items-center gap-2 min-w-0">
                    <i className="w-2 h-2 rounded-full shrink-0" style={{ background: row.color }} />
                    <span className="truncate text-slate-600">{row.name}</span>
                  </span>
                  <span className="font-semibold text-navy tabular-nums">{row.pct}%</span>
                </div>
              )) : (
                <p className="text-xs text-slate-400">No submissions yet.</p>
              )}
            </div>
          </div>
        </section>

        <section className="stat-card xl:col-span-3">
          <h2 className="font-semibold text-navy mb-3">Recent Activity</h2>
          <div className="space-y-3 max-h-56 overflow-auto pr-1">
            {(recentActivity.length ? recentActivity : recentForms.slice(0, 6)).map((item) => {
              const isForm = !item.action
              const title = isForm
                ? `New ${formTypeById(item.form_type)?.short || item.form_type}`
                : item.detail || item.action
              const when = item.created_at
              return (
                <div key={item.id} className="flex gap-2.5">
                  <span className="mt-0.5 w-7 h-7 rounded-lg bg-primary-light text-primary grid place-items-center shrink-0">
                    {isForm ? <Inbox className="w-3.5 h-3.5" /> : <Sparkles className="w-3.5 h-3.5" />}
                  </span>
                  <div className="min-w-0">
                    <p className="text-[12px] font-medium text-navy leading-snug truncate">{title}</p>
                    <p className="text-[10px] text-slate-400 mt-0.5">{relativeTime(when)}</p>
                  </div>
                </div>
              )
            })}
          </div>
        </section>
      </div>

      {/* Tasks / compliance / calendar */}
      <div className="grid lg:grid-cols-12 gap-4">
        <section className="stat-card lg:col-span-4">
          <div className="flex items-center gap-2 mb-3">
            <h2 className="font-semibold text-navy">Tasks Requiring Review</h2>
            {taskTotal > 0 ? <span className="dash-red-badge">{taskTotal}</span> : null}
          </div>
          <div className="space-y-2">
            {tasks.length ? tasks.map((task) => (
              <Link key={task.id} to={task.to} className="dash-task">
                <span className="text-[13px] font-medium text-navy">{task.label}</span>
                <span className="dash-task__count">{task.count}</span>
              </Link>
            )) : (
              <p className="text-xs text-slate-400 py-4">No pending review items.</p>
            )}
          </div>
        </section>

        <section className="stat-card lg:col-span-4">
          <h2 className="font-semibold text-navy mb-3">Approvals</h2>
          <div className="space-y-2.5">
            {recentForms.filter((r) => r.status === 'new').slice(0, 4).map((row) => (
              <Link key={row.id} to={`/forms/${row.form_type}/${row.id}`} className="dash-approval">
                <div className="min-w-0">
                  <p className="text-[13px] font-semibold text-navy truncate">
                    {formTypeById(row.form_type)?.short || row.form_type}: {row.full_name || 'Untitled'}
                  </p>
                  <p className="text-[11px] text-slate-400 truncate">{row.email || row.company || '—'}</p>
                </div>
                <div className="text-right shrink-0">
                  <span className="records-status records-status--pending">Pending</span>
                  <p className="text-[10px] text-slate-400 mt-1">{relativeTime(row.created_at)}</p>
                </div>
              </Link>
            ))}
            {!recentForms.some((r) => r.status === 'new') ? (
              <p className="text-xs text-slate-400 py-4">Nothing waiting for approval.</p>
            ) : null}
          </div>
        </section>

        <section className="stat-card lg:col-span-4">
          <h2 className="font-semibold text-navy mb-3">Compliance Status</h2>
          <div className="flex items-center gap-4">
            <div className="dash-gauge" style={{ '--pct': compliance }}>
              <span>{compliance}%</span>
            </div>
            <div className="space-y-2 min-w-0 flex-1">
              {[
                { label: 'Published CMS fields', ok: compliance >= 80 },
                { label: 'EN / RU locales enabled', ok: (data.completeness || []).filter((l) => l.is_enabled).length >= 2 },
                { label: 'Unread forms cleared', ok: data.forms_new === 0 },
                { label: 'Chat inbox healthy', ok: (data.chat_unread || 0) < 5 },
              ].map((item) => (
                <div key={item.label} className="flex items-center gap-2 text-[12px]">
                  <CheckCircle2 className={`w-3.5 h-3.5 shrink-0 ${item.ok ? 'text-emerald-500' : 'text-slate-300'}`} />
                  <span className="text-slate-600 truncate">{item.label}</span>
                  <span className={`ml-auto text-[10px] font-semibold ${item.ok ? 'text-emerald-600' : 'text-amber-600'}`}>
                    {item.ok ? 'Up to date' : 'Needs attention'}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>

      {/* Table + calendar */}
      <div className="grid xl:grid-cols-12 gap-4">
        <section className="xl:col-span-8">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-navy">Recent Submissions</h2>
            <Link to="/forms/hire" className="text-sm text-primary font-medium inline-flex items-center gap-1">
              View all <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <div className="records-card">
            <div className="records-scroll">
              <table className="records" style={{ minWidth: 760 }}>
                <thead>
                  <tr>
                    <th>Type</th>
                    <th>Name / Title</th>
                    <th>Source</th>
                    <th>Date</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredRows.map((row) => {
                    let payload = {}
                    try {
                      payload = typeof row.payload === 'string' ? JSON.parse(row.payload || '{}') : (row.payload || {})
                    } catch {
                      payload = {}
                    }
                    const type = formTypeById(row.form_type)
                    const when = splitDateTime(row.created_at)
                    const source = sourcePage(payload) || 'Website form'
                    return (
                      <tr key={row.id}>
                        <td>
                          <span className={`records-pill records-pill--${row.form_type}`}>
                            {type?.short || row.form_type}
                          </span>
                        </td>
                        <td>
                          <Link to={`/forms/${row.form_type}/${row.id}`} className="block">
                            <div className="records-stack">
                              <span className="records-name">{row.full_name || '—'}</span>
                              <span className="records-sub">{row.email || formatRecordId(row)}</span>
                            </div>
                          </Link>
                        </td>
                        <td><span className="text-[12px] text-slate-500">{source}</span></td>
                        <td>
                          <div className="records-stack">
                            <span>{when.date}</span>
                            <span className="records-sub">{when.time}</span>
                          </div>
                        </td>
                        <td>
                          <span className={`records-status records-status--${row.status === 'new' ? 'pending' : 'done'}`}>
                            {statusLabel(row.status)}
                          </span>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <section className="stat-card xl:col-span-4">
          <div className="flex items-center gap-2 mb-3">
            <CalendarDays className="w-4 h-4 text-primary" />
            <h2 className="font-semibold text-navy">Calendar & Agenda</h2>
          </div>
          <div className="space-y-3 max-h-[420px] overflow-auto pr-1">
            {agenda.map((day) => (
              <div key={day.key}>
                <p className="text-[11px] font-bold tracking-wide text-slate-400 uppercase mb-1.5">{day.label}</p>
                {day.items.length ? day.items.map((row) => (
                  <Link key={row.id} to={`/forms/${row.form_type}/${row.id}`} className="dash-agenda-item">
                    <span className="text-[11px] font-semibold text-primary tabular-nums">
                      {splitDateTime(row.created_at).time || '—'}
                    </span>
                    <span className="min-w-0">
                      <span className="block text-[12px] font-medium text-navy truncate">
                        {formTypeById(row.form_type)?.short || row.form_type}
                      </span>
                      <span className="block text-[11px] text-slate-400 truncate">{row.full_name || row.email}</span>
                    </span>
                  </Link>
                )) : (
                  <p className="text-[11px] text-slate-400 mb-2 pl-1">No items</p>
                )}
              </div>
            ))}
          </div>
        </section>
      </div>

      {/* Quick links */}
      <section>
        <h2 className="font-semibold text-navy mb-3">Quick Links</h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-3">
          {[
            { to: '/forms/apply', icon: UserRound, title: 'Candidate Forms', text: 'Review job applications' },
            { to: '/forms/hire', icon: Briefcase, title: 'Hiring Requests', text: 'Business talent requests' },
            { to: '/forms/partner', icon: Handshake, title: 'Partner Inbox', text: 'Partnership inquiries' },
            { to: '/chat', icon: MessageCircle, title: 'Live Chat', text: 'Talk to site visitors' },
            { to: '/pages', icon: FileText, title: 'CMS Pages', text: 'Edit website content' },
            { to: '/reports', icon: ClipboardList, title: 'Reports', text: 'Trends and coverage' },
          ].map((link) => (
            <Link key={link.to} to={link.to} className="dash-link">
              <span className="dash-link__icon"><link.icon className="w-4 h-4" /></span>
              <span>
                <span className="block text-[13px] font-semibold text-navy">{link.title}</span>
                <span className="block text-[11px] text-slate-400 mt-0.5">{link.text}</span>
              </span>
            </Link>
          ))}
        </div>
      </section>
    </div>
  )
}
