import { useEffect, useMemo, useRef, useState } from 'react'
import { flattenPageFields } from '@site/lib/cmsEdit.js'
import { api } from '../../api/client.js'
import PageCanvas from './PageCanvas.jsx'
import { CanvasSkeleton } from '../loaders/Loaders.jsx'

const FALLBACK_SLUGS = new Set(['forms-ui', 'chat-widget'])

function findCanvasField(fields, key) {
  if (!key) return null
  const needle = String(key).trim()
  return (
    fields.find((item) => item.key === needle)
    || fields.find((item) => item.field_key === needle)
    || fields.find((item) => item.key?.endsWith(`.${needle}`))
    || fields.find((item) => `${item.section_key || ''}.${item.field_key}` === needle)
    || fields.find((item) => needle.endsWith(`.${item.field_key}`) && item.field_key)
    || null
  )
}

function mergePageContent(bundle, page, liveDraft, locale = 'en') {
  const next = { ...(bundle || {}) }
  const slugMap = { ...(next[page.slug] || {}) }
  for (const section of page.sections || []) {
    for (const field of section.fields || []) {
      slugMap[`${section.key}.${field.field_key}`] = field.value || ''
    }
  }
  // Instant editor typing — don't wait for autosave round-trip
  if (liveDraft?.key && liveDraft.values && Object.prototype.hasOwnProperty.call(liveDraft.values, locale)) {
    slugMap[liveDraft.key] = liveDraft.values[locale] ?? ''
  }
  next[page.slug] = slugMap
  return next
}

export default function SiteCanvas({ page, selectedId, onSelect, locale = 'en', liveDraft = null }) {
  const iframeRef = useRef(null)
  const fieldsRef = useRef([])
  const onSelectRef = useRef(onSelect)
  const [bundle, setBundle] = useState({})
  const [bundleLocale, setBundleLocale] = useState('')
  const [paintedSrc, setPaintedSrc] = useState('')
  const [frameHeight, setFrameHeight] = useState(900)

  const fields = useMemo(() => flattenPageFields(page), [page])
  const selectedKey = useMemo(
    () => fields.find((field) => field.id === selectedId)?.key || null,
    [fields, selectedId],
  )
  const content = useMemo(
    () => mergePageContent(bundle, page, liveDraft, locale),
    [bundle, page, liveDraft, locale],
  )

  fieldsRef.current = fields
  onSelectRef.current = onSelect

  useEffect(() => {
    api(`/api/content/draft-bundle?locale=${locale}`)
      .then((data) => setBundle(data.content || {}))
      .catch(() => setBundle({}))
      .finally(() => setBundleLocale(locale))
  }, [locale, page])

  const previewSrc = `/preview.html?slug=${encodeURIComponent(page.slug)}&path=${encodeURIComponent(page.path || '/')}&locale=${encodeURIComponent(locale)}`
  const previewReady = bundleLocale === locale && paintedSrc === previewSrc

  useEffect(() => {
    // Never keep the preview covered if the frame fails to report back.
    const timer = setTimeout(() => setPaintedSrc(previewSrc), 10000)
    return () => clearTimeout(timer)
  }, [previewSrc])

  useEffect(() => {
    const iframe = iframeRef.current
    if (!iframe) return undefined

    const send = () => {
      iframe.contentWindow?.postMessage(
        {
          type: 'CMS_STATE',
          content,
          fields: fieldsRef.current,
          selectedKey,
          locale,
          slug: page.slug,
          path: page.path,
        },
        '*',
      )
    }

    const onMessage = (event) => {
      const data = event.data
      if (!data || typeof data !== 'object') return
      if (data.type === 'CMS_READY') send()
      if (data.type === 'CMS_PAINTED') setPaintedSrc(data.src)
      if (data.type === 'CMS_SELECT' && data.key) {
        const field = findCanvasField(fieldsRef.current, data.key)
        if (field) {
          console.info('[CMS] selected from preview:', data.key, field.label)
          onSelectRef.current(field)
        } else {
          console.error('[CMS] preview click field NOT FOUND:', data.key, {
            available: fieldsRef.current.map((f) => f.key),
          })
        }
      }
      if (data.type === 'CMS_HEIGHT' && data.height) {
        // Cap runaway heights from 100svh ↔ iframe feedback loops
        const next = Math.max(640, Number(data.height) || 900)
        setFrameHeight(Math.min(next, 14000))
      }
    }

    window.addEventListener('message', onMessage)
    iframe.addEventListener('load', send)
    send()
    const retry = setInterval(send, 400)
    const stopRetry = setTimeout(() => clearInterval(retry), 12000)
    return () => {
      window.removeEventListener('message', onMessage)
      iframe.removeEventListener('load', send)
      clearInterval(retry)
      clearTimeout(stopRetry)
    }
  }, [content, fields, locale, page.path, page.slug, selectedKey])

  if (FALLBACK_SLUGS.has(page.slug)) {
    return <PageCanvas page={page} selectedId={selectedId} onSelect={onSelect} locale={locale} />
  }

  return (
    <div className="canvas-page rounded-[28px] overflow-hidden">
      <div className="px-8 py-5 border-b border-[#eef2f8] flex items-center justify-between bg-white">
        <div>
          <p className="text-[11px] font-bold tracking-[0.16em] text-primary uppercase">Live preview</p>
          <p className="text-sm text-slate-500">{page.path}</p>
        </div>
        <span className="text-[11px] font-semibold text-slate-400">
          Full site page · click a text to edit · buttons stay static
        </span>
      </div>
      <div className="relative">
        <CanvasSkeleton active={!previewReady} />
        <iframe
          ref={iframeRef}
          title={`Preview ${page.title}`}
          src={previewSrc}
          className="block w-full bg-white border-0"
          style={{ height: frameHeight, pointerEvents: 'auto' }}
        />
      </div>
    </div>
  )
}
