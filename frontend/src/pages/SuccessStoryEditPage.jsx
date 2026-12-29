import { useEffect, useState } from 'react'
import { Link, Navigate, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api/client'
import { FormSkeleton, Spinner } from '../components/loaders/Loaders.jsx'

const EMPTY = {
  title: '',
  slug: '',
  category: 'Placement Stories',
  audience: 'For Professionals',
  summary: '',
  body: '',
  name: '',
  role: '',
  quote: '',
  image_url: '',
  hired_weeks: 4,
  trained_weeks: 4,
  remote: true,
  skills: '',
  story_date: new Date().toISOString().slice(0, 10),
  impact: 80,
  is_featured: false,
  is_active: true,
  sort_order: 0,
}

const CATEGORIES = ['Placement Stories', 'Career Growth', 'Business Impact', 'Hiring Success']
const AUDIENCES = ['For Professionals', 'For Businesses']

export default function SuccessStoryEditPage() {
  const { id } = useParams()
  const isNew = id === 'new'
  const navigate = useNavigate()
  const [form, setForm] = useState(EMPTY)
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState('')
  const [loading, setLoading] = useState(!isNew)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (isNew) {
      setForm(EMPTY)
      setPreview('')
      setLoading(false)
      return
    }
    setLoading(true)
    api(`/api/success-stories/${id}`)
      .then((item) => {
        setForm({
          title: item.title || '',
          slug: item.slug || '',
          category: item.category || 'Placement Stories',
          audience: item.audience || 'For Professionals',
          summary: item.summary || '',
          body: item.body || '',
          name: item.name || '',
          role: item.role || '',
          quote: item.quote || '',
          image_url: item.image_url || '',
          hired_weeks: Number(item.hired_weeks) || 4,
          trained_weeks: Number(item.trained_weeks) || 4,
          remote: Boolean(item.remote),
          skills: Array.isArray(item.skills) ? item.skills.join(', ') : '',
          story_date: item.story_date || '',
          impact: Number(item.impact) || 80,
          is_featured: Boolean(item.is_featured),
          is_active: Boolean(item.is_active),
          sort_order: Number(item.sort_order) || 0,
        })
        setPreview(item.image_url || '')
        setError('')
      })
      .catch((err) => setError(err.message || 'Story not found'))
      .finally(() => setLoading(false))
  }, [id, isNew])

  const setField = (key, value) => setForm((prev) => ({ ...prev, [key]: value }))

  const onFile = (event) => {
    const next = event.target.files?.[0] || null
    setFile(next)
    if (next) setPreview(URL.createObjectURL(next))
  }

  const save = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      const body = new FormData()
      body.set('title', form.title.trim())
      body.set('slug', form.slug.trim())
      body.set('category', form.category)
      body.set('audience', form.audience)
      body.set('summary', form.summary.trim())
      body.set('body', form.body.trim())
      body.set('name', form.name.trim())
      body.set('role', form.role.trim())
      body.set('quote', form.quote.trim())
      body.set('image_url', form.image_url.trim())
      body.set('hired_weeks', String(form.hired_weeks))
      body.set('trained_weeks', String(form.trained_weeks))
      body.set('remote', form.remote ? 'true' : 'false')
      body.set('skills', form.skills.trim())
      body.set('story_date', form.story_date)
      body.set('impact', String(form.impact))
      body.set('is_featured', form.is_featured ? 'true' : 'false')
      body.set('is_active', form.is_active ? 'true' : 'false')
      body.set('sort_order', String(form.sort_order))
      if (file) body.set('image', file)

      if (isNew) {
        const created = await api('/api/success-stories', { method: 'POST', body, formData: true })
        navigate(`/success-stories/${created.id}`, { replace: true })
      } else {
        await api(`/api/success-stories/${id}`, { method: 'PATCH', body, formData: true })
        navigate('/success-stories')
      }
    } catch (err) {
      setError(err.message || 'Could not save story')
    } finally {
      setSaving(false)
    }
  }

  if (!isNew && !loading && error && error.toLowerCase().includes('not found')) {
    return <Navigate to="/success-stories" replace />
  }

  return (
    <div className="records-page" style={{ maxWidth: 920 }}>
      <button type="button" className="detail-back" onClick={() => navigate('/success-stories')}>
        Back to stories
      </button>

      <div className="records-toolbar" style={{ marginTop: '0.75rem' }}>
        <h1>
          {isNew ? 'Add story' : 'Edit story'}
          <span>{form.category}</span>
        </h1>
      </div>

      {loading ? (
        <FormSkeleton />
      ) : (
        <form className="records-card" style={{ padding: '1.25rem' }} onSubmit={save}>
          {error ? <p className="text-sm text-red-600 mb-3">{error}</p> : null}

          <div className="grid gap-4">
            <label className="grid gap-1.5">
              <span className="text-sm font-medium text-slate-700">Title</span>
              <input className="input" required value={form.title} onChange={(e) => setField('title', e.target.value)} />
            </label>

            <div className="grid sm:grid-cols-2 gap-4">
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Category</span>
                <select className="input" value={form.category} onChange={(e) => setField('category', e.target.value)}>
                  {CATEGORIES.map((item) => <option key={item} value={item}>{item}</option>)}
                </select>
              </label>
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Audience</span>
                <select className="input" value={form.audience} onChange={(e) => setField('audience', e.target.value)}>
                  {AUDIENCES.map((item) => <option key={item} value={item}>{item}</option>)}
                </select>
              </label>
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Person name</span>
                <input className="input" value={form.name} onChange={(e) => setField('name', e.target.value)} />
              </label>
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Role</span>
                <input className="input" value={form.role} onChange={(e) => setField('role', e.target.value)} />
              </label>
            </div>

            <label className="grid gap-1.5">
              <span className="text-sm font-medium text-slate-700">Summary</span>
              <textarea
                className="input"
                style={{ height: 'auto', minHeight: 90, lineHeight: 1.5, paddingTop: 12, paddingBottom: 12 }}
                value={form.summary}
                onChange={(e) => setField('summary', e.target.value)}
              />
            </label>

            <label className="grid gap-1.5">
              <span className="text-sm font-medium text-slate-700">Full story</span>
              <textarea
                className="input"
                style={{ height: 'auto', minHeight: 140, lineHeight: 1.5, paddingTop: 12, paddingBottom: 12 }}
                value={form.body}
                onChange={(e) => setField('body', e.target.value)}
              />
            </label>

            <label className="grid gap-1.5">
              <span className="text-sm font-medium text-slate-700">Quote</span>
              <textarea
                className="input"
                style={{ height: 'auto', minHeight: 80, lineHeight: 1.5, paddingTop: 12, paddingBottom: 12 }}
                value={form.quote}
                onChange={(e) => setField('quote', e.target.value)}
              />
            </label>

            <div className="grid sm:grid-cols-3 gap-4">
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Hired weeks</span>
                <input className="input" type="number" min="0" value={form.hired_weeks} onChange={(e) => setField('hired_weeks', e.target.value)} />
              </label>
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Trained weeks</span>
                <input className="input" type="number" min="0" value={form.trained_weeks} onChange={(e) => setField('trained_weeks', e.target.value)} />
              </label>
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Impact score</span>
                <input className="input" type="number" min="0" max="100" value={form.impact} onChange={(e) => setField('impact', e.target.value)} />
              </label>
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Story date</span>
                <input className="input" type="date" value={form.story_date} onChange={(e) => setField('story_date', e.target.value)} />
              </label>
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Skills (comma separated)</span>
                <input className="input" value={form.skills} onChange={(e) => setField('skills', e.target.value)} placeholder="CRM, Writing, English" />
              </label>
            </div>

            <div className="grid sm:grid-cols-2 gap-4 items-start">
              <div className="grid gap-3">
                <label className="grid gap-1.5">
                  <span className="text-sm font-medium text-slate-700">Upload image</span>
                  <input className="input" type="file" accept="image/*" onChange={onFile} style={{ paddingTop: 10 }} />
                </label>
                <label className="grid gap-1.5">
                  <span className="text-sm font-medium text-slate-700">Or image URL</span>
                  <input className="input" value={form.image_url} onChange={(e) => { setField('image_url', e.target.value); if (!file) setPreview(e.target.value) }} />
                </label>
              </div>
              {preview ? (
                <img src={preview} alt="" style={{ width: '100%', maxHeight: 180, objectFit: 'cover', borderRadius: 14, border: '1px solid #e2eaf6' }} />
              ) : (
                <div style={{ minHeight: 140, borderRadius: 14, border: '1px dashed #c5d4ef', background: '#f8fbff' }} />
              )}
            </div>

            <div className="grid sm:grid-cols-3 gap-4">
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Status</span>
                <select className="input" value={form.is_active ? '1' : '0'} onChange={(e) => setField('is_active', e.target.value === '1')}>
                  <option value="1">Active</option>
                  <option value="0">Inactive</option>
                </select>
              </label>
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Featured</span>
                <select className="input" value={form.is_featured ? '1' : '0'} onChange={(e) => setField('is_featured', e.target.value === '1')}>
                  <option value="0">No</option>
                  <option value="1">Yes (hero card)</option>
                </select>
              </label>
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Sort order</span>
                <input className="input" type="number" value={form.sort_order} onChange={(e) => setField('sort_order', e.target.value)} />
              </label>
            </div>
          </div>

          <div className="flex flex-wrap gap-2 mt-5">
            <button type="submit" className="btn-primary" disabled={saving}>
              {saving ? <Spinner /> : null}
              {saving ? 'Saving…' : isNew ? 'Create story' : 'Save changes'}
            </button>
            <Link to="/success-stories" className="btn-ghost">Cancel</Link>
          </div>
        </form>
      )}
    </div>
  )
}
