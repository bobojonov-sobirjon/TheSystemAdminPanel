import { useEffect, useState } from 'react'
import { Link, Navigate, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api/client'
import { FormSkeleton, Spinner } from '../components/loaders/Loaders.jsx'

const EMPTY = {
  title: '',
  job_type: 'remote',
  is_active: true,
  location: 'Remote',
  employment_type: 'full-time',
  description: '',
  sort_order: 0,
}

export default function JobEditPage() {
  const { id } = useParams()
  const isNew = id === 'new'
  const navigate = useNavigate()
  const [form, setForm] = useState(EMPTY)
  const [loading, setLoading] = useState(!isNew)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (isNew) {
      setForm(EMPTY)
      setLoading(false)
      return
    }
    setLoading(true)
    api(`/api/jobs/${id}`)
      .then((item) => {
        setForm({
          title: item.title || '',
          job_type: item.job_type || 'remote',
          is_active: Boolean(item.is_active),
          location: item.location || 'Remote',
          employment_type: item.employment_type || 'full-time',
          description: item.description || '',
          sort_order: Number(item.sort_order) || 0,
        })
        setError('')
      })
      .catch((err) => setError(err.message || 'Job not found'))
      .finally(() => setLoading(false))
  }, [id, isNew])

  const setField = (key, value) => setForm((prev) => ({ ...prev, [key]: value }))

  const save = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      const body = {
        ...form,
        title: form.title.trim(),
        location: form.location.trim() || 'Remote',
        description: form.description.trim(),
        sort_order: Number(form.sort_order) || 0,
      }
      if (isNew) {
        const created = await api('/api/jobs', { method: 'POST', body })
        navigate(`/jobs/${created.id}`, { replace: true })
      } else {
        await api(`/api/jobs/${id}`, { method: 'PATCH', body })
        navigate('/jobs')
      }
    } catch (err) {
      setError(err.message || 'Could not save job')
    } finally {
      setSaving(false)
    }
  }

  if (!isNew && !loading && error && error.toLowerCase().includes('not found')) {
    return <Navigate to="/jobs" replace />
  }

  return (
    <div className="records-page" style={{ maxWidth: 820 }}>
      <button type="button" className="detail-back" onClick={() => navigate('/jobs')}>
        Back to jobs
      </button>

      <div className="records-toolbar" style={{ marginTop: '0.75rem' }}>
        <h1>
          {isNew ? 'Add job' : 'Edit job'}
          <span>{form.job_type === 'talent' ? 'Talent role' : 'Remote job'}</span>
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
              <input
                className="input"
                required
                value={form.title}
                onChange={(e) => setField('title', e.target.value)}
                placeholder="e.g. Customer Support Specialist"
              />
            </label>

            <div className="grid sm:grid-cols-2 gap-4">
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Type</span>
                <select
                  className="input"
                  value={form.job_type}
                  onChange={(e) => setField('job_type', e.target.value)}
                >
                  <option value="remote">Remote Job (Apply form)</option>
                  <option value="talent">Talent Role (Hire form)</option>
                </select>
              </label>

              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Status</span>
                <select
                  className="input"
                  value={form.is_active ? '1' : '0'}
                  onChange={(e) => setField('is_active', e.target.value === '1')}
                >
                  <option value="1">Active</option>
                  <option value="0">Inactive</option>
                </select>
              </label>
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Location</span>
                <input
                  className="input"
                  value={form.location}
                  onChange={(e) => setField('location', e.target.value)}
                  placeholder="Remote · Uzbekistan"
                />
              </label>

              <label className="grid gap-1.5">
                <span className="text-sm font-medium text-slate-700">Employment</span>
                <select
                  className="input"
                  value={form.employment_type}
                  onChange={(e) => setField('employment_type', e.target.value)}
                >
                  <option value="full-time">Full-time</option>
                  <option value="part-time">Part-time</option>
                  <option value="contract">Contract</option>
                  <option value="internship">Internship</option>
                </select>
              </label>
            </div>

            <label className="grid gap-1.5">
              <span className="text-sm font-medium text-slate-700">Description</span>
              <textarea
                className="input"
                style={{ height: 'auto', minHeight: 140, lineHeight: 1.5, paddingTop: 12, paddingBottom: 12 }}
                value={form.description}
                onChange={(e) => setField('description', e.target.value)}
                placeholder="Short role summary shown on the Jobs page"
              />
            </label>

            <label className="grid gap-1.5 max-w-[180px]">
              <span className="text-sm font-medium text-slate-700">Sort order</span>
              <input
                className="input"
                type="number"
                value={form.sort_order}
                onChange={(e) => setField('sort_order', e.target.value)}
              />
            </label>
          </div>

          <div className="flex flex-wrap gap-2 mt-5">
            <button type="submit" className="btn-primary" disabled={saving}>
              {saving ? <Spinner /> : null}
              {saving ? 'Saving…' : isNew ? 'Create job' : 'Save changes'}
            </button>
            <Link to="/jobs" className="btn-ghost">Cancel</Link>
          </div>
        </form>
      )}
    </div>
  )
}
