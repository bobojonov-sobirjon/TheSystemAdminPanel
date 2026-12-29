import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { LoadError, SettingsSkeleton, Spinner } from '../components/loaders/Loaders.jsx'

export default function SettingsPage() {
  const [data, setData] = useState(null)
  const [siteName, setSiteName] = useState('')
  const [fullName, setFullName] = useState('')
  const [current, setCurrent] = useState('')
  const [next, setNext] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState('')

  const load = () => {
    setError('')
    api('/api/settings')
      .then((res) => {
        setData(res)
        setSiteName(res.site_name || '')
        setFullName(res.user?.full_name || '')
      })
      .catch((err) => setError(err.message || 'Could not load settings'))
  }

  useEffect(() => {
    load()
  }, [])

  const run = async (name, action) => {
    setBusy(name)
    setMessage('')
    setError('')
    try {
      await action()
    } catch (err) {
      setError(err.message || 'Could not save changes')
    } finally {
      setBusy('')
    }
  }

  const save = (e) => {
    e.preventDefault()
    run('profile', async () => {
      const res = await api('/api/settings', {
        method: 'PATCH',
        body: { site_name: siteName, full_name: fullName },
      })
      setData(res)
      setMessage('Settings saved')
    })
  }

  const changePassword = (e) => {
    e.preventDefault()
    run('password', async () => {
      await api('/api/auth/password', {
        method: 'POST',
        body: { current_password: current, new_password: next },
      })
      setCurrent('')
      setNext('')
      setMessage('Password updated')
    })
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <p className="text-[11px] font-bold tracking-[0.18em] text-primary uppercase">Workspace</p>
        <h1 className="mt-1 font-serif text-3xl text-navy">Settings</h1>
      </div>

      {message && <p className="text-sm text-emerald-700 bg-emerald-50 px-4 py-2 rounded-xl">{message}</p>}
      {data && error ? <p className="text-sm text-red-700 bg-red-50 px-4 py-2 rounded-xl">{error}</p> : null}

      {!data ? (error ? <LoadError message={error} onRetry={load} /> : <SettingsSkeleton />) : (
      <>
      <form onSubmit={save} className="stat-card space-y-4">
        <h2 className="font-semibold text-navy">Profile & brand</h2>
        <label className="block text-[13px] font-semibold">Site name
          <input className="input mt-1.5" value={siteName} onChange={(e) => setSiteName(e.target.value)} />
        </label>
        <label className="block text-[13px] font-semibold">Your name
          <input className="input mt-1.5" value={fullName} onChange={(e) => setFullName(e.target.value)} />
        </label>
        <p className="text-sm text-slate-500">Default language: {data.default_locale?.toUpperCase()} · Fallback: {data.fallback_locale?.toUpperCase()}</p>
        <button type="submit" className="btn-primary" disabled={Boolean(busy)}>
          {busy === 'profile' ? <Spinner /> : null}
          Save changes
        </button>
      </form>

      <form onSubmit={changePassword} className="stat-card space-y-4">
        <h2 className="font-semibold text-navy">Password</h2>
        <label className="block text-[13px] font-semibold">Current password
          <input className="input mt-1.5" type="password" value={current} onChange={(e) => setCurrent(e.target.value)} required />
        </label>
        <label className="block text-[13px] font-semibold">New password
          <input className="input mt-1.5" type="password" value={next} onChange={(e) => setNext(e.target.value)} minLength={8} required />
        </label>
        <button type="submit" className="btn-primary" disabled={Boolean(busy)}>
          {busy === 'password' ? <Spinner /> : null}
          Update password
        </button>
      </form>
      </>
      )}
    </div>
  )
}
