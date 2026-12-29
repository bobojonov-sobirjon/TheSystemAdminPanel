import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowLeft,
  ArrowRight,
  CalendarDays,
  ChevronDown,
  Clock,
  Download,
  Filter,
  Inbox,
  Mail,
  Phone,
  User,
} from 'lucide-react'
import { api } from '../api/client'
import { Sk, SkeletonRows } from '../components/loaders/Loaders.jsx'
import { splitDateTime } from '../constants/forms'

/* ─── colour palette per form_type ─── */
const TYPE_COLORS = {
  hire:         { bg: '#eee9ff', text: '#5b4db8', dot: '#7c3aed' },
  apply:        { bg: '#e8f1ff', text: '#1e40af', dot: '#2563eb' },
  partner:      { bg: '#f3e8ff', text: '#6b21a8', dot: '#9333ea' },
  book_call:    { bg: '#e0f2fe', text: '#075985', dot: '#0284c7' },
  contact:      { bg: '#e7f8ef', text: '#14532d', dot: '#16a34a' },
  dispatch:     { bg: '#e6f6f8', text: '#0f766e', dot: '#0d9488' },
  home_service: { bg: '#fff4e5', text: '#92400e', dot: '#d97706' },
  newsletter:   { bg: '#fce7f3', text: '#831843', dot: '#db2777' },
}
const FALLBACK_COLOR = { bg: '#f1f5f9', text: '#475569', dot: '#64748b' }

function typeColor(form_type) { return TYPE_COLORS[form_type] || FALLBACK_COLOR }

const MONTH_NAMES = ['January','February','March','April','May','June',
  'July','August','September','October','November','December']
const DAY_NAMES = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat']

function StatusBadge({ status }) {
  const cls = status === 'new'
    ? 'bg-blue-100 text-blue-700'
    : 'bg-emerald-100 text-emerald-700'
  const label = status === 'new' ? 'Pending' : 'Reviewed'
  return <span className={`inline-flex items-center h-5 px-2 rounded-full text-[10px] font-semibold ${cls}`}>{label}</span>
}

function EventPill({ event, onClick, compact = false }) {
  const c = typeColor(event.form_type)
  return (
    <button
      type="button"
      onClick={onClick}
      className="w-full text-left flex items-center gap-1.5 px-1.5 py-0.5 rounded text-[10px] font-medium truncate hover:opacity-80"
      style={{ background: c.bg, color: c.text }}
    >
      <i className="w-1.5 h-1.5 rounded-full flex-shrink-0" style={{ background: c.dot }} />
      {compact ? event.label : `${splitDateTime(event.created_at).time}  ${event.label}`}
    </button>
  )
}

function DetailPanel({ event, onClose }) {
  if (!event) return null
  const c = typeColor(event.form_type)
  const when = splitDateTime(event.created_at)
  return (
    <aside className="cal-detail">
      <div className="cal-detail__head">
        <div className="flex items-start gap-3">
          <span className="cal-detail__type-dot" style={{ background: c.dot }} />
          <div className="min-w-0 flex-1">
            <p className="text-[11px] font-bold uppercase tracking-wider" style={{ color: c.dot }}>{event.label}</p>
            <h2 className="mt-0.5 text-[15px] font-bold text-navy leading-snug">{event.full_name || '(No name)'}</h2>
          </div>
          <StatusBadge status={event.status} />
        </div>
        <button type="button" onClick={onClose} className="cal-detail__close">✕</button>
      </div>

      <div className="cal-detail__body space-y-3">
        <div className="cal-detail__row">
          <CalendarDays className="w-3.5 h-3.5 text-slate-400 shrink-0" />
          <span>{when.date}{when.time ? ` · ${when.time}` : ''}</span>
        </div>
        {event.email ? (
          <div className="cal-detail__row">
            <Mail className="w-3.5 h-3.5 text-slate-400 shrink-0" />
            <a href={`mailto:${event.email}`} className="text-primary hover:underline truncate">{event.email}</a>
          </div>
        ) : null}
        {event.phone ? (
          <div className="cal-detail__row">
            <Phone className="w-3.5 h-3.5 text-slate-400 shrink-0" />
            <span>{event.phone}</span>
          </div>
        ) : null}
        {event.company ? (
          <div className="cal-detail__row">
            <User className="w-3.5 h-3.5 text-slate-400 shrink-0" />
            <span>{event.company}</span>
          </div>
        ) : null}
        {event.time_zone ? (
          <div className="cal-detail__row">
            <Clock className="w-3.5 h-3.5 text-slate-400 shrink-0" />
            <span>{event.time_zone}</span>
          </div>
        ) : null}
        {event.topic ? (
          <div className="cal-detail__row items-start">
            <Inbox className="w-3.5 h-3.5 text-slate-400 shrink-0 mt-0.5" />
            <span className="leading-snug">{event.topic}</span>
          </div>
        ) : null}
      </div>

      <div className="cal-detail__foot">
        <Link
          to={`/forms/${event.form_type}/${event.id}`}
          className="btn-primary w-full justify-center"
        >
          View full submission
        </Link>
      </div>
    </aside>
  )
}

/* ─── main ─── */
export default function CalendarPage() {
  const now = new Date()
  const [year, setYear]       = useState(now.getFullYear())
  const [month, setMonth]     = useState(now.getMonth() + 1) // 1-based
  const [data, setData]       = useState(null)
  const [loading, setLoading] = useState(true)
  const [selected, setSelected] = useState(null)   // event object
  const [filterType, setFilterType] = useState('')
  const [filterStatus, setFilterStatus] = useState('')
  const [view, setView]       = useState('month') // 'month' | 'list'
  const [filterOpen, setFilterOpen] = useState(false)

  const loadedOnce = useRef(false)
  const firstLoad = loading && !data

  const load = useCallback(() => {
    setLoading(true)
    const params = new URLSearchParams({ year, month })
    if (filterType)   params.set('form_type', filterType)
    if (filterStatus) params.set('status', filterStatus)
    api(`/api/calendar?${params.toString()}`, { track: loadedOnce.current })
      .then((payload) => {
        loadedOnce.current = true
        setData(payload)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [year, month, filterType, filterStatus])

  useEffect(() => { load() }, [load])

  /* build calendar grid (6 weeks × 7 days) */
  const grid = useMemo(() => {
    const firstDay = new Date(year, month - 1, 1).getDay()
    const daysInMonth = new Date(year, month, 0).getDate()
    const dayMap = {}
    ;(data?.events || []).forEach((e) => {
      const d = e.day
      if (!dayMap[d]) dayMap[d] = []
      dayMap[d].push(e)
    })
    const cells = []
    // blank prefix
    for (let i = 0; i < firstDay; i++) cells.push(null)
    for (let d = 1; d <= daysInMonth; d++) {
      const key = `${year}-${String(month).padStart(2,'0')}-${String(d).padStart(2,'0')}`
      cells.push({ d, key, events: dayMap[key] || [] })
    }
    // pad to multiple of 7
    while (cells.length % 7 !== 0) cells.push(null)
    return cells
  }, [data, year, month])

  const prevMonth = () => {
    if (month === 1) { setYear(y => y - 1); setMonth(12) }
    else setMonth(m => m - 1)
  }
  const nextMonth = () => {
    if (month === 12) { setYear(y => y + 1); setMonth(1) }
    else setMonth(m => m + 1)
  }
  const goToday = () => { setYear(now.getFullYear()); setMonth(now.getMonth() + 1) }

  const metrics = data?.metrics || {}
  const isCurrentMonth = year === now.getFullYear() && month === (now.getMonth() + 1)
  const todayKey = `${now.getFullYear()}-${String(now.getMonth()+1).padStart(2,'0')}-${String(now.getDate()).padStart(2,'0')}`

  return (
    <div className="cal-page">
      {/* ── PAGE HEADER ── */}
      <div className="cal-page__head">
        <div>
          <p className="text-[11px] font-bold tracking-[0.18em] text-primary uppercase">Submissions</p>
          <h1 className="mt-1 font-serif text-2xl sm:text-3xl text-navy">Calendar &amp; Agenda</h1>
          <p className="mt-1.5 text-sm text-slate-500">Submissions by date — click a card to view details.</p>
        </div>
        <div className="flex items-center gap-2 mt-3 sm:mt-0 flex-wrap">
          <a href="/api/calendar/export" className="btn-ghost !h-9 !px-3 text-xs gap-1.5">
            <Download className="w-3.5 h-3.5" />
            Export
          </a>
        </div>
      </div>

      {/* ── METRICS ── */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {[
          { label: 'Total submissions', value: metrics.total ?? '—' },
          { label: 'Pending review', value: metrics.new ?? '—', highlight: (metrics.new || 0) > 0 },
          { label: 'Reviewed', value: metrics.read ?? '—' },
          { label: `This month`, value: metrics.month_total ?? '—' },
          { label: 'New this month', value: metrics.month_new ?? '—', highlight: (metrics.month_new || 0) > 0 },
        ].map((m) => (
          <div key={m.label} className="stat-card !p-4">
            <p className="text-[11px] text-slate-500">{m.label}</p>
            <p className={`mt-1 text-2xl font-bold ${m.highlight ? 'text-primary' : 'text-navy'}`}>
              {firstLoad ? <Sk inline w={44} h={20} /> : m.value}
            </p>
          </div>
        ))}
      </div>

      {/* ── TYPE LEGEND ── */}
      {(data?.by_type || []).length > 0 && (
        <div className="flex flex-wrap gap-2">
          {(data.by_type).map((t) => {
            const c = typeColor(t.form_type)
            return (
              <button
                key={t.form_type}
                type="button"
                onClick={() => setFilterType(filterType === t.form_type ? '' : t.form_type)}
                className={`inline-flex items-center gap-1.5 h-7 px-2.5 rounded-full text-[11px] font-semibold border transition-all
                  ${filterType === t.form_type ? 'border-transparent shadow-sm' : 'border-[#e5e9f0] bg-white hover:border-primary/30'}`}
                style={filterType === t.form_type ? { background: c.bg, color: c.text, borderColor: c.dot } : {}}
              >
                <i className="w-1.5 h-1.5 rounded-full" style={{ background: c.dot }} />
                {t.label}
                <span className="opacity-60">({t.count})</span>
              </button>
            )
          })}
          {(filterType || filterStatus) && (
            <button
              type="button"
              onClick={() => { setFilterType(''); setFilterStatus('') }}
              className="inline-flex items-center gap-1 h-7 px-2.5 rounded-full text-[11px] font-semibold border border-rose-200 bg-rose-50 text-rose-600"
            >
              ✕ Clear filters
            </button>
          )}
        </div>
      )}

      {/* ── MAIN LAYOUT ── */}
      <div className={`cal-layout ${selected ? 'cal-layout--split' : ''}`}>
        <div className="cal-body">
          {/* Nav row */}
          <div className="cal-nav">
            <div className="flex items-center gap-2">
              <button type="button" className="cal-nav__btn" onClick={prevMonth}>
                <ArrowLeft className="w-4 h-4" />
              </button>
              <h2 className="cal-nav__title">{MONTH_NAMES[month - 1]} {year}</h2>
              <button type="button" className="cal-nav__btn" onClick={nextMonth}>
                <ArrowRight className="w-4 h-4" />
              </button>
              {!isCurrentMonth && (
                <button type="button" className="cal-today-btn" onClick={goToday}>Today</button>
              )}
            </div>

            <div className="flex items-center gap-2">
              {/* Status filter */}
              <div className="relative">
                <button
                  type="button"
                  className="cal-filter-btn"
                  onClick={() => setFilterOpen(v => !v)}
                >
                  <Filter className="w-3.5 h-3.5" />
                  Status{filterStatus ? `: ${filterStatus}` : ''}
                  <ChevronDown className="w-3 h-3 opacity-60" />
                </button>
                {filterOpen && (
                  <div className="cal-filter-menu">
                    {['', 'new', 'read'].map((s) => (
                      <button
                        key={s || 'all'}
                        type="button"
                        className={`cal-filter-menu__item ${filterStatus === s ? 'is-active' : ''}`}
                        onClick={() => { setFilterStatus(s); setFilterOpen(false) }}
                      >
                        {s === '' ? 'All statuses' : s === 'new' ? 'Pending' : 'Reviewed'}
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {/* View toggle */}
              <div className="flex rounded-lg border border-[#e2eaf6] overflow-hidden">
                {[['month', 'Month'], ['list', 'List']].map(([v, label]) => (
                  <button
                    key={v}
                    type="button"
                    onClick={() => setView(v)}
                    className={`px-3 h-8 text-xs font-semibold transition-colors
                      ${view === v ? 'bg-primary text-white' : 'text-slate-600 hover:bg-slate-50'}`}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* MONTH GRID */}
          {view === 'month' && (
            <div className="cal-grid">
              {DAY_NAMES.map((d) => (
                <div key={d} className="cal-grid__header">{d}</div>
              ))}
              {grid.map((cell, i) => {
                if (!cell) return <div key={`blank-${i}`} className="cal-cell cal-cell--blank" />
                const isToday = cell.key === todayKey
                const shown = cell.events.slice(0, 3)
                const extra = cell.events.length - shown.length
                return (
                  <div key={cell.key} className={`cal-cell ${isToday ? 'cal-cell--today' : ''}`}>
                    <span className={`cal-cell__num ${isToday ? 'cal-cell__num--today' : ''}`}>
                      {cell.d}
                    </span>
                    <div className="cal-cell__events space-y-0.5 mt-0.5">
                      {firstLoad && i % 3 === 0 ? <Sk h={16} r={4} /> : null}
                      {shown.map((e) => (
                        <EventPill
                          key={e.id}
                          event={e}
                          onClick={() => setSelected(selected?.id === e.id ? null : e)}
                        />
                      ))}
                      {extra > 0 && (
                        <p className="text-[9px] text-slate-400 pl-1">+{extra} more</p>
                      )}
                    </div>
                  </div>
                )
              })}
            </div>
          )}

          {/* LIST VIEW */}
          {view === 'list' && (
            <div className="space-y-2">
              {firstLoad && [0, 1, 2, 3].map((n) => (
                <div key={n} className="stat-card !p-4"><Sk w={110} h={10} /><Sk w={220} h={13} className="mt-3" /></div>
              ))}
              {!loading && (data?.events || []).length === 0 && (
                <div className="text-center py-14 text-slate-400">
                  <CalendarDays className="w-8 h-8 mx-auto mb-2 opacity-40" />
                  <p className="text-sm">No submissions in {MONTH_NAMES[month-1]} {year}</p>
                </div>
              )}
              {(data?.events || []).map((e) => {
                const c = typeColor(e.form_type)
                const when = splitDateTime(e.created_at)
                const isActive = selected?.id === e.id
                return (
                  <button
                    key={e.id}
                    type="button"
                    onClick={() => setSelected(isActive ? null : e)}
                    className={`w-full text-left stat-card !p-3 flex items-center gap-3 transition-all hover:shadow-md
                      ${isActive ? 'ring-2 ring-primary/30' : ''}`}
                  >
                    <i className="w-2 h-2 rounded-full flex-shrink-0 mt-0.5" style={{ background: c.dot }} />
                    <div className="min-w-0 flex-1 grid sm:grid-cols-[1fr_auto] gap-1">
                      <div className="min-w-0">
                        <span className="text-[11px] font-semibold" style={{ color: c.text }}>{e.label}</span>
                        <p className="text-sm font-semibold text-navy truncate mt-0.5">
                          {e.full_name || '(Unknown)'}
                          {e.company ? <span className="font-normal text-slate-500"> · {e.company}</span> : null}
                        </p>
                        {e.topic && <p className="text-[11px] text-slate-400 truncate mt-0.5">{e.topic}</p>}
                      </div>
                      <div className="text-right shrink-0">
                        <p className="text-[11px] text-slate-500">{when.date}</p>
                        <p className="text-[10px] text-slate-400">{when.time}</p>
                        <div className="mt-1"><StatusBadge status={e.status} /></div>
                      </div>
                    </div>
                  </button>
                )
              })}
            </div>
          )}
        </div>

        {/* DETAIL PANEL */}
        <DetailPanel event={selected} onClose={() => setSelected(null)} />
      </div>

      {/* ── RECENT SIDEBAR (when no detail selected) ── */}
      {!selected && (
        <section>
          <h2 className="font-semibold text-navy mb-3">Recent Submissions</h2>
          <div className="records-card">
            <div className="records-scroll">
              <table className="records" style={{ minWidth: 620 }}>
                <thead>
                  <tr>
                    <th>Type</th>
                    <th>Name</th>
                    <th>Company / Email</th>
                    <th>Date</th>
                    <th>Status</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {(data?.recent_events || []).map((e) => {
                    const c = typeColor(e.form_type)
                    const when = splitDateTime(e.created_at)
                    return (
                      <tr key={e.id} onClick={() => setSelected(e)} style={{ cursor: 'pointer' }}>
                        <td>
                          <span
                            className="inline-flex items-center gap-1.5 text-[11px] font-semibold px-2 py-0.5 rounded-full"
                            style={{ background: c.bg, color: c.text }}
                          >
                            <i className="w-1.5 h-1.5 rounded-full" style={{ background: c.dot }} />
                            {e.label}
                          </span>
                        </td>
                        <td>
                          <div className="records-stack">
                            <span className="records-name">{e.full_name || '—'}</span>
                          </div>
                        </td>
                        <td>
                          <div className="records-stack">
                            <span>{e.company || '—'}</span>
                            <span className="records-sub">{e.email}</span>
                          </div>
                        </td>
                        <td>
                          <div className="records-stack">
                            <span>{when.date}</span>
                            <span className="records-sub">{when.time}</span>
                          </div>
                        </td>
                        <td><StatusBadge status={e.status} /></td>
                        <td>
                          <Link
                            to={`/forms/${e.form_type}/${e.id}`}
                            className="text-primary text-xs font-semibold hover:underline"
                            onClick={(ev) => ev.stopPropagation()}
                          >
                            View →
                          </Link>
                        </td>
                      </tr>
                    )
                  })}
                  {firstLoad && <SkeletonRows columns={6} rows={5} />}
                  {!loading && !data && (
                    <tr><td colSpan={6} className="text-center text-slate-400 py-8 text-sm">Could not load submissions</td></tr>
                  )}
                  {data && (data.recent_events || []).length === 0 && (
                    <tr><td colSpan={6} className="text-center text-slate-400 py-8 text-sm">No submissions yet</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      )}
    </div>
  )
}
