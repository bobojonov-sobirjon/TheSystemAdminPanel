import { useEffect, useState } from 'react'
import { api } from '../api/client'

function pct(n, d) {
  if (!d) return 0
  return Math.round((n / d) * 100)
}

export default function LanguagesPage() {
  const [locales, setLocales] = useState([])

  const load = () => api('/api/locales').then(setLocales)

  useEffect(() => {
    load()
  }, [])

  const makeDefault = async (code) => {
    await api(`/api/locales/${code}`, { method: 'PATCH', body: { is_default: true } })
    load()
  }

  return (
    <div className="max-w-4xl mx-auto">
      <p className="text-[11px] font-bold tracking-[0.18em] text-primary uppercase">Localization</p>
      <h1 className="mt-1 font-serif text-3xl text-navy">Languages</h1>
      <p className="mt-2 text-sm text-slate-500 max-w-xl">
        Default is English. Russian is live alongside it — no other languages.
      </p>

      <div className="mt-8 space-y-4">
        {locales.map((loc) => (
          <article key={loc.code} className="stat-card">
            <div className="flex flex-col sm:flex-row sm:items-center gap-4">
              <div className="w-12 h-12 rounded-2xl bg-primary-light text-primary grid place-items-center font-bold">
                {loc.short_label}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <h2 className="font-semibold text-navy">{loc.label}</h2>
                  {!!loc.is_default && <span className="badge badge-new">Default</span>}
                  {!loc.is_enabled && <span className="badge badge-archived">Disabled</span>}
                </div>
                <p className="text-sm text-slate-500 mt-1">
                  {pct(loc.filled, loc.total)}% drafted · {pct(loc.published, loc.total)}% published
                  {loc.unpublished ? ` · ${loc.unpublished} unpublished` : ''}
                </p>
                <div className="mt-2 h-2 rounded-full bg-slate-100 overflow-hidden">
                  <div className="h-full bg-primary" style={{ width: `${pct(loc.filled, loc.total)}%` }} />
                </div>
              </div>
              <div className="flex gap-2">
                {!loc.is_default && (
                  <button type="button" className="btn-ghost !h-10" onClick={() => makeDefault(loc.code)}>
                    Make default
                  </button>
                )}
              </div>
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}
