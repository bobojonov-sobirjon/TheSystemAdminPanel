import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Search } from 'lucide-react'
import { api } from '../api/client'
import { CardsSkeleton, LoadError } from '../components/loaders/Loaders.jsx'

function pct(filled, total) {
  if (!total) return 0
  return Math.round((filled / total) * 100)
}

export default function PagesListPage({ shared = false }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [q, setQ] = useState('')

  const load = () => {
    setError('')
    api('/api/pages')
      .then(setData)
      .catch((err) => setError(err.message || 'Could not load pages'))
  }

  useEffect(() => {
    load()
  }, [])

  const pages = useMemo(() => {
    if (!data) return []
    return data.pages.filter((page) => {
      const isShared = page.group_key === 'global'
      if (shared !== isShared) return false
      if (page.slug === 'forms-ui') return false
      if (!q.trim()) return true
      return `${page.title} ${page.path}`.toLowerCase().includes(q.trim().toLowerCase())
    })
  }, [data, q, shared])

  const groups = useMemo(() => {
    const map = new Map()
    pages.forEach((page) => {
      if (!map.has(page.group_key)) map.set(page.group_key, [])
      map.get(page.group_key).push(page)
    })
    return [...map.entries()]
  }, [pages])

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="text-[11px] font-bold tracking-[0.18em] text-primary uppercase">CMS</p>
          <h1 className="mt-1 font-serif text-3xl text-navy">{shared ? 'Shared content' : 'Pages'}</h1>
          <p className="mt-2 text-sm text-slate-500 max-w-xl">
            {shared
              ? 'Header, navigation, footer, and chat widget copy. Form fields stay static.'
              : 'Open a page, click a main text to edit EN and RU. Form inputs stay static.'}
          </p>
        </div>
        <div className="relative w-full sm:w-72">
          <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 pointer-events-none z-[1]" />
          <input className="input !pl-10" placeholder="Search pages by title or path…" value={q} onChange={(e) => setQ(e.target.value)} />
          {!q && <p className="mt-1.5 text-[10px] text-slate-400">Filters page cards by name or URL path</p>}
        </div>
      </div>

      <div className="mt-8 space-y-8">
        {!data && (error ? <LoadError message={error} onRetry={load} /> : <CardsSkeleton />)}
        {groups.map(([key, list]) => (
          <section key={key}>
            <h2 className="text-sm font-semibold text-slate-500 mb-3 capitalize">
              {data.groups.find((g) => g.key === key)?.label || key}
            </h2>
            <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
              {list.map((page) => {
                const en = page.completeness.find((c) => c.code === 'en')
                const ru = page.completeness.find((c) => c.code === 'ru')
                const unpublished = page.completeness.reduce((n, c) => n + (c.unpublished || 0), 0)
                return (
                  <Link
                    key={page.id}
                    to={`/pages/${page.id}`}
                    className="stat-card hover:-translate-y-0.5 transition-transform"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <h3 className="font-semibold text-navy">{page.title}</h3>
                        <p className="text-xs text-slate-400 mt-1">{page.path}</p>
                      </div>
                      <ArrowRight className="w-4 h-4 text-primary mt-1" />
                    </div>
                    <div className="mt-4 flex items-center gap-4 text-xs text-slate-500">
                      <span>{page.sections_count} sections</span>
                      <span>{page.fields_count} texts</span>
                    </div>
                    <div className="mt-4 space-y-2">
                      <div className="flex items-center justify-between text-[11px]">
                        <span>EN {pct(en?.filled, en?.total)}%</span>
                        <span>RU {pct(ru?.filled, ru?.total)}%</span>
                      </div>
                      <div className="h-1.5 rounded-full bg-slate-100 overflow-hidden flex">
                        <div className="h-full bg-primary" style={{ width: `${pct(en?.filled, en?.total) / 2}%` }} />
                        <div className="h-full bg-[#0f1f3f]" style={{ width: `${pct(ru?.filled, ru?.total) / 2}%` }} />
                      </div>
                      {unpublished > 0 && (
                        <p className="text-[11px] text-amber-600 font-medium">{unpublished} unpublished changes</p>
                      )}
                    </div>
                  </Link>
                )
              })}
            </div>
          </section>
        ))}
      </div>
    </div>
  )
}
