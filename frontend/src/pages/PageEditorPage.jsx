import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, Check, Monitor, RotateCcw, Smartphone, Tablet } from 'lucide-react'
import { api } from '../api/client'
import { EditorSkeleton, LoadError, Spinner } from '../components/loaders/Loaders.jsx'
import SiteCanvas from '../components/editor/SiteCanvas.jsx'
import Inspector from '../components/editor/Inspector.jsx'
import { isOverCharLimit } from '../lib/fieldLimits.js'

export default function PageEditorPage() {
  const { id } = useParams()
  const [page, setPage] = useState(null)
  const [loadError, setLoadError] = useState('')
  const [locale, setLocale] = useState('en')
  const [selected, setSelected] = useState(null)
  const [values, setValues] = useState({ en: '', ru: '' })
  const [saving, setSaving] = useState(false)
  const [publishing, setPublishing] = useState(false)
  const [width, setWidth] = useState('desktop')
  const timer = useRef(null)

  const load = useCallback(async (loc = locale, track = false) => {
    const data = await api(`/api/pages/${id}?locale=${loc}&mode=draft`, { track })
    setPage(data)
    return data
  }, [id, locale])

  const open = () => {
    setLoadError('')
    load('en')
      .then((data) => {
        const def = data.locales.find((l) => l.is_default)?.code || 'en'
        setLocale(def)
        if (def !== 'en') return load(def)
        return undefined
      })
      .catch((err) => setLoadError(err.message || 'Could not open this page'))
  }

  useEffect(() => {
    open()
  }, [id])

  useEffect(() => {
    if (!selected) return
    Promise.all(['en', 'ru'].map((code) => api(`/api/pages/${id}?locale=${code}&mode=draft`))).then((pages) => {
      const next = {}
      pages.forEach((p, i) => {
        const code = ['en', 'ru'][i]
        const field = p.sections.flatMap((s) => s.fields).find((f) => f.id === selected.id)
        next[code] = field?.draft_value || ''
      })
      setValues(next)
    })
  }, [selected?.id, id])

  const unpublished = useMemo(() => {
    if (!page?.completeness) return 0
    return page.completeness.reduce((n, c) => n + (c.unpublished || 0), 0)
  }, [page])

  const onSelect = (field) => setSelected(field)

  const onChange = (code, value) => {
    setValues((prev) => ({ ...prev, [code]: value }))
    if (!selected) return
    clearTimeout(timer.current)
    if (isOverCharLimit(selected, value)) {
      setSaving(false)
      return
    }
    setSaving(true)
    timer.current = setTimeout(async () => {
      await api(`/api/content/fields/${selected.id}`, {
        method: 'PATCH',
        body: { locale: code, value },
      })
      await load(locale)
      setSaving(false)
    }, 400)
  }

  const publish = async () => {
    setPublishing(true)
    try {
      await api(`/api/content/pages/${id}/publish`, { method: 'POST', body: { locale }, track: true })
      await load(locale, true)
    } finally {
      setPublishing(false)
    }
  }

  const discard = async () => {
    await api(`/api/content/pages/${id}/discard`, { method: 'POST', body: { locale }, track: true })
    await load(locale, true)
    if (selected) setSelected({ ...selected })
  }

  const changeLocale = async (code) => {
    setLocale(code)
    await load(code, true)
  }

  if (!page) {
    if (loadError) return <div className="p-8"><LoadError message={loadError} onRetry={open} /></div>
    return <EditorSkeleton />
  }

  const widthClass = width === 'mobile' ? 'max-w-[390px]' : width === 'tablet' ? 'max-w-[768px]' : 'max-w-[1440px]'

  return (
    <div className="h-full flex flex-col">
      <header className="h-16 shrink-0 bg-white border-b border-[#e8eef7] px-4 flex items-center gap-3">
        <Link to="/pages" className="btn-ghost !h-10 !px-3">
          <ArrowLeft className="w-4 h-4" />
        </Link>
        <div className="min-w-0">
          <p className="text-[11px] text-slate-400 font-medium">{page.group_label}</p>
          <h1 className="text-sm font-semibold text-navy truncate">{page.title}</h1>
        </div>
        <div className="ml-auto flex items-center gap-2">
          <div className="hidden md:flex gap-1 p-1 rounded-xl bg-slate-100">
            {[
              ['desktop', Monitor],
              ['tablet', Tablet],
              ['mobile', Smartphone],
            ].map(([key, Icon]) => (
              <button
                key={key}
                type="button"
                onClick={() => setWidth(key)}
                className={`w-9 h-8 grid place-items-center rounded-lg ${width === key ? 'bg-white shadow-sm text-navy' : 'text-slate-400'}`}
              >
                <Icon className="w-4 h-4" />
              </button>
            ))}
          </div>
          <div className="flex gap-1 p-1 rounded-xl bg-slate-100">
            {page.locales.filter((l) => l.is_enabled).map((loc) => (
              <button
                key={loc.code}
                type="button"
                onClick={() => changeLocale(loc.code)}
                className={`h-8 px-3 rounded-lg text-xs font-semibold ${locale === loc.code ? 'bg-white shadow-sm text-navy' : 'text-slate-500'}`}
              >
                {loc.short_label}
              </button>
            ))}
          </div>
          <button type="button" className="btn-ghost !h-10" onClick={discard}>
            <RotateCcw className="w-4 h-4" /> Discard
          </button>
          <button type="button" className="btn-primary !h-10" onClick={publish} disabled={publishing}>
            {publishing ? <Spinner /> : <Check className="w-4 h-4" />}
            {publishing ? 'Publishing…' : `Publish ${locale.toUpperCase()}`}
          </button>
        </div>
      </header>

      {unpublished > 0 && (
        <div className="bg-amber-50 text-amber-800 text-xs font-medium px-4 py-2 border-b border-amber-100">
          {unpublished} unpublished draft change{unpublished === 1 ? '' : 's'} on this page.
        </div>
      )}

      <div className="flex-1 min-h-0 grid grid-cols-[1fr_360px]">
        <div className="overflow-auto bg-[#eef2f7] p-6">
          <div className={`mx-auto ${widthClass} transition-all`}>
            <SiteCanvas
              page={page}
              locale={locale}
              selectedId={selected?.id}
              onSelect={onSelect}
              liveDraft={
                selected
                  ? {
                      key: selected.key || selected.field_key,
                      values,
                    }
                  : null
              }
            />
          </div>
        </div>
        <aside className="bg-white border-l border-[#e8eef7] min-h-0 overflow-hidden">
          <Inspector
            page={page}
            field={selected}
            locale={locale}
            locales={page.locales}
            values={values}
            saving={saving}
            onChange={onChange}
            onSelect={onSelect}
            onLocale={changeLocale}
          />
        </aside>
      </div>
    </div>
  )
}
