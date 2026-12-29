import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  Eye,
  EyeOff,
  Pencil,
  Plus,
  Search,
  Sparkles,
  Star,
  Trash2,
} from 'lucide-react'
import { api } from '../api/client'
import { Sk, SkeletonRows } from '../components/loaders/Loaders.jsx'

export default function SuccessStoriesAdminPage() {
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [category, setCategory] = useState('')
  const [active, setActive] = useState('')
  const [q, setQ] = useState('')
  const [draftQ, setDraftQ] = useState('')
  const [busyId, setBusyId] = useState(null)

  const [featuredOnly, setFeaturedOnly] = useState(false)

  const load = () => {
    const params = new URLSearchParams()
    if (category) params.set('category', category)
    if (active) params.set('active', active)
    if (q) params.set('q', q)
    api(`/api/success-stories?${params.toString()}`, { track: Boolean(data) })
      .then((payload) => {
        setError('')
        setData(payload)
      })
      .catch((err) => setError(err.message || 'Could not load stories'))
  }

  useEffect(() => {
    load()
  }, [category, active, q])

  const items = (data?.items || []).filter((item) => (featuredOnly ? item.is_featured : true))
  const counts = data?.counts || {}
  const categories = data?.meta?.categories || []

  const toggleActive = async (item) => {
    setBusyId(item.id)
    try {
      const body = new FormData()
      body.set('is_active', item.is_active ? 'false' : 'true')
      await api(`/api/success-stories/${item.id}`, { method: 'PATCH', body, formData: true, track: true })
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
      await api(`/api/success-stories/${item.id}`, { method: 'DELETE', track: true })
      load()
    } catch (err) {
      window.alert(err.message || 'Could not delete story')
    } finally {
      setBusyId(null)
    }
  }

  return (
    <div className="records-page cms-list-page">
      <div className="records-toolbar">
        <h1>
          Success Stories
          <span>{data ? `${items.length} stories` : error ? null : <Sk inline w={72} h={12} />}</span>
        </h1>
        <div className="records-toolbar__actions">
          <button type="button" className="btn-primary" onClick={() => navigate('/success-stories/new')}>
            <Plus className="w-4 h-4" />
            Add story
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
            placeholder="Search title, name, role…"
          />
          <button type="submit">Search</button>
        </form>
        <div className="cms-list-chips">
          <button
            type="button"
            className={!category && !active && !featuredOnly ? 'is-on' : undefined}
            onClick={() => { setCategory(''); setActive(''); setFeaturedOnly(false) }}
          >
            All{data ? ` (${counts.all ?? 0})` : ''}
          </button>
          <button
            type="button"
            className={active === '1' ? 'is-on' : undefined}
            onClick={() => { setActive('1'); setCategory(''); setFeaturedOnly(false) }}
          >
            Active{data ? ` (${counts.active ?? 0})` : ''}
          </button>
          <button
            type="button"
            className={active === '0' ? 'is-on' : undefined}
            onClick={() => { setActive('0'); setCategory(''); setFeaturedOnly(false) }}
          >
            Inactive{data ? ` (${counts.inactive ?? 0})` : ''}
          </button>
          <button
            type="button"
            className={featuredOnly ? 'is-on' : undefined}
            onClick={() => { setFeaturedOnly(true); setActive(''); setCategory('') }}
          >
            Featured{data ? ` (${counts.featured ?? 0})` : ''}
          </button>
          {categories.map((item) => (
            <button
              key={item}
              type="button"
              className={category === item ? 'is-on' : undefined}
              onClick={() => { setCategory(item); setActive(''); setFeaturedOnly(false) }}
            >
              {item}
            </button>
          ))}
        </div>
      </div>

      {error ? <p className="cms-list-error">{error}</p> : null}

      <div className="records-card cms-list-card">
        <div className="records-scroll">
          <table className="records cms-list-table">
            <thead>
              <tr>
                <th>Story</th>
                <th>Category</th>
                <th>Audience</th>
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
                      <Sparkles />
                      <strong>No stories yet</strong>
                      <p>Add your first success story for the public page.</p>
                      <button type="button" className="btn-primary" onClick={() => navigate('/success-stories/new')}>
                        <Plus className="w-4 h-4" />
                        Add story
                      </button>
                    </div>
                  </td>
                </tr>
              ) : (
                items.map((item) => (
                  <tr key={item.id}>
                    <td>
                      <div className="cms-list-entity">
                        {item.image_url ? (
                          <img className="cms-list-thumb" src={item.image_url} alt="" />
                        ) : (
                          <span className="cms-list-avatar is-blue">
                            <Star />
                          </span>
                        )}
                        <div className="records-stack">
                          <Link to={`/success-stories/${item.id}`} className="records-id">
                            {item.is_featured ? <Star className="cms-list-star" /> : null}
                            {item.title}
                          </Link>
                          <span className="records-sub">{item.name} · {item.role}</span>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className="cms-list-badge is-blue">{item.category}</span>
                    </td>
                    <td>
                      <span className="cms-list-muted">{item.audience}</span>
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
                        >
                          {item.is_active ? <Eye /> : <EyeOff />}
                          {item.is_active ? 'On' : 'Off'}
                        </button>
                        <Link to={`/success-stories/${item.id}`} className="cms-list-action">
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
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
