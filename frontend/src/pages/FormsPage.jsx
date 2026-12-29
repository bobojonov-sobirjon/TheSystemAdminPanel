import { useEffect, useMemo, useRef, useState } from 'react'
import { Navigate, useNavigate, useParams } from 'react-router-dom'
import {
  ArrowUpDown,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  Filter,
  Search,
} from 'lucide-react'
import { api } from '../api/client'
import { Sk, SkeletonRows } from '../components/loaders/Loaders.jsx'
import {
  FORM_TYPES,
  formPipeline,
  formSchema,
  formTypeById,
  formatRecordId,
  payloadGet,
  resolveField,
  splitDateTime,
  statusLabel,
} from '../constants/forms'
import { notifyFormsChanged } from '../lib/formsNotify'

const PAGE_SIZES = [10, 25, 50]

function pageList(page, totalPages) {
  if (totalPages <= 7) return Array.from({ length: totalPages }, (_, i) => i + 1)
  const items = [1]
  const start = Math.max(2, page - 1)
  const end = Math.min(totalPages - 1, page + 1)
  if (start > 2) items.push('…')
  for (let n = start; n <= end; n += 1) items.push(n)
  if (end < totalPages - 1) items.push('…')
  items.push(totalPages)
  return items
}

function TableCell({ row, col }) {
  if (col.type === 'person') {
    return (
      <div className="records-stack">
        <span className="records-name">{row.full_name || payloadGet(row.payload, [col.nameKey]) || '—'}</span>
        <span className="records-sub">{row.email || payloadGet(row.payload, [col.emailKey]) || '—'}</span>
      </div>
    )
  }
  return <span className="records-muted">{resolveField(row, { keys: col.keys, key: col.keys?.[0] })}</span>
}

export default function FormsPage() {
  const { type } = useParams()
  const navigate = useNavigate()
  const meta = formTypeById(type)
  const schema = formSchema(type)
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [status, setStatus] = useState('')
  const [q, setQ] = useState('')
  const [draftQ, setDraftQ] = useState('')
  const [jobId, setJobId] = useState('')
  const [jobs, setJobs] = useState([])
  const [selected, setSelected] = useState([])
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(25)
  const [sortKey, setSortKey] = useState('created_at')
  const [sortDir, setSortDir] = useState('desc')
  const [filterOpen, setFilterOpen] = useState(false)
  const [bulkOpen, setBulkOpen] = useState(false)
  const [busy, setBusy] = useState(false)
  const markedType = useRef('')
  const pipeline = formPipeline(meta?.id)
  const isJobForm = meta?.id === 'apply' || meta?.id === 'hire'

  const load = (track = false) => {
    if (!meta) return
    const params = new URLSearchParams()
    params.set('form_type', meta.id)
    if (status) params.set('status', status)
    if (q) params.set('q', q)
    if (jobId) params.set('job_id', jobId)
    api(`/api/forms?${params.toString()}`, { track })
      .then((payload) => {
        setError('')
        setData(payload)
      })
      .catch((err) => setError(err.message || 'Could not load submissions'))
  }

  useEffect(() => {
    setData(null)
    setQ('')
    setDraftQ('')
    setStatus('')
    setJobId('')
    setSelected([])
    setPage(1)
    setFilterOpen(false)
    setBulkOpen(false)
    markedType.current = ''
  }, [type])

  useEffect(() => {
    if (!meta) return undefined
    const t = setTimeout(() => load(Boolean(data)), 200)
    return () => clearTimeout(t)
  }, [type, status, q, jobId])

  useEffect(() => {
    if (!isJobForm) {
      setJobs([])
      return
    }
    api('/api/jobs')
      .then((payload) => setJobs(payload.items || []))
      .catch(() => setJobs([]))
  }, [isJobForm, type])

  useEffect(() => {
    if (!meta || !data) return undefined
    // Keep pipeline forms (apply/hire) as "new" until an admin moves them
    if (meta.id === 'apply' || meta.id === 'hire') return undefined
    if (markedType.current === meta.id) return undefined
    const unread = (data.items || []).filter(
      (item) => item.form_type === meta.id && item.status === 'new',
    )
    markedType.current = meta.id
    if (!unread.length) {
      notifyFormsChanged()
      return undefined
    }
    let cancelled = false
    Promise.all(
      unread.map((item) => api(`/api/forms/${item.id}`, { method: 'PATCH', body: { status: 'read' } })),
    )
      .then(() => {
        if (cancelled) return
        notifyFormsChanged()
        load()
      })
      .catch(() => {})
    return () => {
      cancelled = true
    }
  }, [data, meta])

  const items = useMemo(() => {
    const list = Array.isArray(data?.items) ? data.items.filter((item) => item.form_type === meta?.id) : []
    const sorted = [...list].sort((a, b) => {
      const dir = sortDir === 'asc' ? 1 : -1
      if (sortKey === 'name') return a.full_name.localeCompare(b.full_name) * dir
      if (sortKey === 'status') return String(a.status).localeCompare(String(b.status)) * dir
      return String(a.created_at).localeCompare(String(b.created_at)) * dir
    })
    return sorted
  }, [data, meta, sortKey, sortDir])

  const total = items.length
  const totalPages = Math.max(1, Math.ceil(total / pageSize))
  const currentPage = Math.min(page, totalPages)
  const from = total === 0 ? 0 : (currentPage - 1) * pageSize + 1
  const to = Math.min(total, currentPage * pageSize)
  const rows = items.slice((currentPage - 1) * pageSize, currentPage * pageSize)
  const allVisibleSelected = rows.length > 0 && rows.every((row) => selected.includes(row.id))
  const rangeLabel = total === 0 ? '0 of 0' : `${from}–${to} of ${total.toLocaleString()}`

  if (!meta) return <Navigate to={`/forms/${FORM_TYPES[0].id}`} replace />

  const toggleSort = (key) => {
    if (sortKey === key) setSortDir((value) => (value === 'asc' ? 'desc' : 'asc'))
    else {
      setSortKey(key)
      setSortDir(key === 'created_at' ? 'desc' : 'asc')
    }
  }

  const toggleAll = () => {
    if (allVisibleSelected) {
      const ids = new Set(rows.map((row) => row.id))
      setSelected((prev) => prev.filter((id) => !ids.has(id)))
    } else {
      setSelected((prev) => [...new Set([...prev, ...rows.map((row) => row.id)])])
    }
  }

  const toggleOne = (id) => {
    setSelected((prev) => (prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]))
  }

  const open = (id) => {
    navigate(`/forms/${meta.id}/${id}`)
  }

  const markSelectedRead = async () => {
    if (!selected.length) return
    setBusy(true)
    try {
      await Promise.all(selected.map((id) => api(`/api/forms/${id}`, { method: 'PATCH', body: { status: 'read' } })))
      setBulkOpen(false)
      setSelected([])
      notifyFormsChanged()
      load()
    } finally {
      setBusy(false)
    }
  }

  if (error && !data) {
    return <p className="text-red-500 text-sm">{error}</p>
  }

  const columns = schema.table || []

  return (
    <div className="records-page">
      <div className="records-toolbar">
        <h1>
          {meta.label}
          <span> {data ? `(${rangeLabel})` : <Sk inline w={64} h={12} />}</span>
        </h1>
        <div className="records-toolbar__actions">
          <div className="relative">
            <button type="button" className="records-btn" onClick={() => { setBulkOpen((v) => !v); setFilterOpen(false) }}>
              Bulk Actions
              <ChevronDown className="w-3.5 h-3.5" />
            </button>
            {bulkOpen && (
              <div className="records-menu">
                <button type="button" disabled={!selected.length || busy} onClick={markSelectedRead}>
                  Mark as Read {selected.length ? `(${selected.length})` : ''}
                </button>
              </div>
            )}
          </div>
          <div className="relative">
            <button
              type="button"
              className={`records-icon-btn ${filterOpen || status || q || jobId ? 'is-on' : ''}`}
              onClick={() => { setFilterOpen((v) => !v); setBulkOpen(false) }}
              aria-label="Filter"
            >
              <Filter className="w-4 h-4" />
            </button>
            {filterOpen && (
              <div className="records-filter">
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-slate-400" />
                  <input
                    className="records-filter__input"
                    placeholder="Name, email, company"
                    value={draftQ}
                    onChange={(e) => setDraftQ(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        setQ(draftQ)
                        setPage(1)
                      }
                    }}
                  />
                </div>
                <div className="records-filter__chips">
                  <button
                    type="button"
                    className={status === '' ? 'is-on' : ''}
                    onClick={() => { setStatus(''); setPage(1) }}
                  >
                    All
                  </button>
                  {pipeline.map((item) => (
                    <button
                      key={item.id}
                      type="button"
                      className={status === item.id ? 'is-on' : ''}
                      onClick={() => { setStatus(item.id); setPage(1) }}
                    >
                      {item.label}
                      {data?.status_counts?.[item.id] != null ? ` (${data.status_counts[item.id]})` : ''}
                    </button>
                  ))}
                </div>
                {isJobForm ? (
                  <label className="grid gap-1 mt-3">
                    <span className="text-xs font-semibold text-slate-500">Linked job</span>
                    <select
                      className="input"
                      value={jobId}
                      onChange={(e) => { setJobId(e.target.value); setPage(1) }}
                      style={{ height: 40 }}
                    >
                      <option value="">All openings</option>
                      {jobs.map((job) => (
                        <option key={job.id} value={job.id}>
                          {job.title} ({job.job_type})
                        </option>
                      ))}
                    </select>
                  </label>
                ) : null}
                <button
                  type="button"
                  className="records-filter__apply"
                  onClick={() => { setQ(draftQ); setPage(1); setFilterOpen(false) }}
                >
                  Apply
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      <section className="records-card">
        {data && rows.length === 0 ? (
          <p className="records-empty">No submissions yet.</p>
        ) : (
          <div className="records-scroll">
            <table className="records">
              <thead>
                <tr>
                  <th className="records-check-col">
                    <input type="checkbox" checked={allVisibleSelected} onChange={toggleAll} />
                  </th>
                  <th>
                    <button type="button" className="records-th" onClick={() => toggleSort('created_at')}>
                      Record ID <ArrowUpDown />
                    </button>
                  </th>
                  {columns.map((col) => (
                    <th key={col.label}>{col.label}</th>
                  ))}
                  <th>
                    <button type="button" className="records-th" onClick={() => toggleSort('created_at')}>
                      Submitted <ArrowUpDown />
                    </button>
                  </th>
                  <th>
                    <button type="button" className="records-th" onClick={() => toggleSort('status')}>
                      Status <ArrowUpDown />
                    </button>
                  </th>
                </tr>
              </thead>
              <tbody>
                {!data ? <SkeletonRows columns={columns.length + 3} rows={8} checkbox /> : null}
                {rows.map((row) => {
                  const when = splitDateTime(row.created_at)
                  const isSelected = selected.includes(row.id)
                  return (
                    <tr
                      key={row.id}
                      className={isSelected ? 'is-selected' : ''}
                      onClick={() => open(row.id)}
                    >
                      <td className="records-check-col" onClick={(e) => e.stopPropagation()}>
                        <input type="checkbox" checked={isSelected} onChange={() => toggleOne(row.id)} />
                      </td>
                      <td>
                        <button type="button" className="records-id" onClick={() => open(row.id)}>
                          {formatRecordId(row)}
                        </button>
                      </td>
                      {columns.map((col) => (
                        <td key={col.label}>
                          <TableCell row={row} col={col} />
                        </td>
                      ))}
                      <td>
                        <div className="records-stack">
                          <span>{when.date}</span>
                          <span className="records-sub">{when.time}</span>
                        </div>
                      </td>
                      <td>
                        <span className={`records-status records-status--${row.status === 'new' ? 'pending' : row.status}`}>
                          {statusLabel(meta.id, row.status)}
                        </span>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}

        <div className="records-foot">
          <label className="records-pagesize">
            <select
              value={pageSize}
              onChange={(e) => {
                setPageSize(Number(e.target.value))
                setPage(1)
              }}
            >
              {PAGE_SIZES.map((size) => (
                <option key={size} value={size}>{size}</option>
              ))}
            </select>
          </label>
          <span className="records-range">{data ? rangeLabel : <Sk inline w={64} h={12} />}</span>
          <div className="records-pager">
            <button type="button" disabled={currentPage <= 1} onClick={() => setPage((p) => Math.max(1, p - 1))}>
              <ChevronLeft className="w-4 h-4" />
            </button>
            {pageList(currentPage, totalPages).map((item, index) =>
              item === '…' ? (
                <span key={`e${index}`} className="records-pager__dots">…</span>
              ) : (
                <button
                  key={item}
                  type="button"
                  className={item === currentPage ? 'is-active' : ''}
                  onClick={() => setPage(item)}
                >
                  {item}
                </button>
              ),
            )}
            <button type="button" disabled={currentPage >= totalPages} onClick={() => setPage((p) => Math.min(totalPages, p + 1))}>
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </section>
    </div>
  )
}
