import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  Briefcase,
  Eye,
  EyeOff,
  Globe2,
  MapPin,
  Pencil,
  Plus,
  Search,
  Trash2,
  UsersRound,
} from 'lucide-react'
import { api } from '../api/client'
import { Sk, SkeletonRows } from '../components/loaders/Loaders.jsx'

const TYPE_META = {
  remote: { label: 'Remote Job', icon: Globe2, tone: 'blue' },
  talent: { label: 'Talent Role', icon: UsersRound, tone: 'teal' },
}

const EMP_LABEL = {
  'full-time': 'Full-time',
  'part-time': 'Part-time',
  contract: 'Contract',
  internship: 'Internship',
}

export default function JobsPage() {
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [jobType, setJobType] = useState('')
  const [active, setActive] = useState('')
  const [q, setQ] = useState('')
  const [draftQ, setDraftQ] = useState('')
  const [busyId, setBusyId] = useState(null)

  const load = () => {
    const params = new URLSearchParams()
    if (jobType) params.set('job_type', jobType)
    if (active) params.set('active', active)
    if (q) params.set('q', q)
    api(`/api/jobs?${params.toString()}`, { track: Boolean(data) })
      .then((payload) => {
        setError('')
        setData(payload)
      })
      .catch((err) => setError(err.message || 'Could not load jobs'))
  }

  useEffect(() => {
    load()
  }, [jobType, active, q])

  const items = data?.items || []
  const counts = data?.counts || {}

  const toggleActive = async (item) => {
    setBusyId(item.id)
    try {
      await api(`/api/jobs/${item.id}`, {
        method: 'PATCH',
        body: { is_active: !item.is_active },
        track: true,
      })
      load()
    } catch (err) {
      window.alert(err.message || 'Could not update status')
    } finally {
      setBusyId(null)
    }
  }

  const remove = async (item) => {
    if (!window.confirm(`Delete “${item.title}”?`)) return
    setBusyId(item.id)
    try {
      await api(`/api/jobs/${item.id}`, { method: 'DELETE', track: true })
      load()
    } catch (err) {
      window.alert(err.message || 'Could not delete job')
    } finally {
      setBusyId(null)
    }
  }

  const chips = useMemo(() => {
    const count = (n) => (data ? ` (${n})` : '')
    return [
      { id: '', label: `All${count(counts.all ?? items.length)}` },
      { id: 'remote', label: `Remote${count(counts.remote ?? 0)}`, filter: 'type' },
      { id: 'talent', label: `Talent${count(counts.talent ?? 0)}`, filter: 'type' },
      { id: '1', label: `Active${count(counts.active ?? 0)}`, filter: 'active' },
      { id: '0', label: `Inactive${count(counts.inactive ?? 0)}`, filter: 'active' },
    ]
  }, [data])

  return (
    <div className="records-page cms-list-page">
      <div className="records-toolbar">
        <h1>
          Jobs
          <span>{data ? `${items.length} listings` : error ? null : <Sk inline w={72} h={12} />}</span>
        </h1>
        <div className="records-toolbar__actions">
          <button type="button" className="btn-primary" onClick={() => navigate('/jobs/new')}>
            <Plus className="w-4 h-4" />
            Add job
          </button>
        </div>
      </div>

      <div className="cms-list-toolbar">
        <form
          className="cms-list-search"
          onSubmit={(e) => {
            e.preventDefault()
            setQ(draftQ.trim())
          }}
        >
          <Search className="cms-list-search__icon" />
          <input
            value={draftQ}
            onChange={(e) => setDraftQ(e.target.value)}
            placeholder="Search title, location, description…"
          />
          <button type="submit">Search</button>
        </form>
        <div className="cms-list-chips">
          {chips.map((chip) => {
            const isOn =
              chip.filter === 'type'
                ? jobType === chip.id
                : chip.filter === 'active'
                  ? active === chip.id
                  : !jobType && !active && chip.id === ''
            return (
              <button
                key={`${chip.filter || 'all'}-${chip.id}`}
                type="button"
                className={isOn ? 'is-on' : undefined}
                onClick={() => {
                  if (!chip.filter) {
                    setJobType('')
                    setActive('')
                    return
                  }
                  if (chip.filter === 'type') {
                    setJobType(chip.id)
                    setActive('')
                  } else {
                    setActive(chip.id)
                    setJobType('')
                  }
                }}
              >
                {chip.label}
              </button>
            )
          })}
        </div>
      </div>

      {error ? <p className="cms-list-error">{error}</p> : null}

      <div className="records-card cms-list-card">
        <div className="records-scroll">
          <table className="records cms-list-table">
            <thead>
              <tr>
                <th>Job</th>
                <th>Type</th>
                <th>Employment</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {!data ? (
                error ? null : <SkeletonRows columns={5} avatar />
              ) : !items.length ? (
                <tr>
                  <td colSpan={5}>
                    <div className="cms-list-empty">
                      <Briefcase />
                      <strong>No jobs yet</strong>
                      <p>Add your first listing to show openings on the site.</p>
                      <button type="button" className="btn-primary" onClick={() => navigate('/jobs/new')}>
                        <Plus className="w-4 h-4" />
                        Add job
                      </button>
                    </div>
                  </td>
                </tr>
              ) : (
                items.map((item) => {
                  const type = TYPE_META[item.job_type] || TYPE_META.remote
                  const TypeIcon = type.icon
                  return (
                    <tr key={item.id}>
                      <td>
                        <div className="cms-list-entity">
                          <span className={`cms-list-avatar is-${type.tone}`}>
                            <TypeIcon />
                          </span>
                          <div className="records-stack">
                            <Link to={`/jobs/${item.id}`} className="records-id">
                              {item.title}
                            </Link>
                            <span className="records-sub cms-list-sub">
                              <MapPin />
                              {item.location || 'Remote'}
                            </span>
                          </div>
                        </div>
                      </td>
                      <td>
                        <span className={`cms-list-badge is-${type.tone}`}>
                          <TypeIcon />
                          {type.label}
                        </span>
                      </td>
                      <td>
                        <span className="cms-list-muted">
                          {EMP_LABEL[item.employment_type] || item.employment_type}
                        </span>
                      </td>
                      <td>
                        <span className={item.is_active ? 'records-yes' : 'records-no'}>
                          {item.is_active ? 'Active' : 'Inactive'}
                        </span>
                      </td>
                      <td>
                        <div className="cms-list-actions">
                          <button
                            type="button"
                            className={`cms-list-toggle ${item.is_active ? 'is-on' : ''}`}
                            disabled={busyId === item.id}
                            onClick={() => toggleActive(item)}
                            title={item.is_active ? 'Deactivate' : 'Activate'}
                          >
                            {item.is_active ? <Eye /> : <EyeOff />}
                            {item.is_active ? 'On' : 'Off'}
                          </button>
                          <Link to={`/jobs/${item.id}`} className="cms-list-action">
                            <Pencil />
                            Edit
                          </Link>
                          <button
                            type="button"
                            className="cms-list-action is-danger"
                            disabled={busyId === item.id}
                            onClick={() => remove(item)}
                          >
                            <Trash2 />
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      <p className="cms-list-hint">
        <Briefcase />
        Remote jobs open the Apply form. Talent roles open the Hire form.
      </p>
    </div>
  )
}
