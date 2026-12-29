import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { MemoryRouter } from 'react-router-dom'
import { CmsProvider } from '@site/context/CmsContext.jsx'
import { bindCmsEditables, matchFieldKey } from '@site/lib/cmsEdit.js'
import { getSitePage } from '@site/pageRegistry.jsx'
import './preview.css'

function PreviewApp() {
  const params = new URLSearchParams(window.location.search)
  const slug = params.get('slug') || 'home'
  const path = params.get('path') || '/'
  const [locale, setLocale] = useState(params.get('locale') || 'en')
  const [content, setContent] = useState({})
  const [fields, setFields] = useState([])
  const [selectedKey, setSelectedKey] = useState(null)
  const fieldsRef = useRef([])
  const gotState = useRef(false)

  const selectKey = (key) => {
    if (!key) {
      console.error('[CMS preview] selectKey called with empty key')
      return
    }
    console.info('[CMS preview] selectKey:', key)
    setSelectedKey(key)
    window.parent.postMessage({ type: 'CMS_SELECT', key }, '*')
  }

  useEffect(() => {
    fieldsRef.current = fields
  }, [fields])

  useEffect(() => {
    const onMessage = (event) => {
      if (event.data?.type !== 'CMS_STATE') return
      gotState.current = true
      const nextFields = event.data.fields || []
      const nextContent = event.data.content || {}
      setContent(nextContent)
      setFields(nextFields)
      setSelectedKey(event.data.selectedKey || null)
      if (event.data.locale) setLocale(event.data.locale)
      const home = nextContent.home || {}
      const statKeys = Object.keys(home).filter((k) => k.startsWith('stats.'))
      console.info('[CMS preview] CMS_STATE received', {
        slug,
        selectedKey: event.data.selectedKey || null,
        fieldCount: nextFields.length,
        statFieldKeys: nextFields.filter((f) => String(f.key || '').includes('stat_')).map((f) => f.key),
        contentStatKeys: statKeys,
        stat0: home['stats.stat_0_value'],
      })
    }
    window.addEventListener('message', onMessage)
    window.parent.postMessage({ type: 'CMS_READY' }, '*')
    const ping = setInterval(() => {
      if (!gotState.current) window.parent.postMessage({ type: 'CMS_READY' }, '*')
    }, 250)
    return () => {
      window.removeEventListener('message', onMessage)
      clearInterval(ping)
    }
  }, [])

  const preview = useMemo(
    () => ({
      enabled: true,
      selectedKey,
      onSelect: selectKey,
      staticKeys: new Set(fields.filter((field) => field.static).map((field) => field.key)),
      fallbackKeys: new Set(fields.filter((field) => field.is_fallback).map((field) => field.key)),
    }),
    [fields, selectedKey],
  )

  const Page = getSitePage(slug)

  useLayoutEffect(() => {
    const root = document.getElementById('root')
    // If AOS CSS still loads somehow, force visible state in the editor preview
    root?.querySelectorAll('[data-aos]').forEach((el) => el.classList.add('aos-animate'))
    const stop = bindCmsEditables(root, fields, selectedKey, selectKey)
    window.parent.postMessage(
      { type: 'CMS_HEIGHT', height: Math.max(document.documentElement.scrollHeight, document.body.scrollHeight) },
      '*',
    )
    if (gotState.current) {
      window.parent.postMessage({ type: 'CMS_PAINTED', src: window.location.pathname + window.location.search }, '*')
    }
    return stop
  }, [content, fields, selectedKey, slug])

  useEffect(() => {
    const onClick = (event) => {
      const path = typeof event.composedPath === 'function' ? event.composedPath() : []
      const target = path.find((node) => node instanceof Element)
        || (event.target instanceof Element ? event.target : event.target?.parentElement)
      if (!(target instanceof Element)) return
      if (target.closest('input, textarea, select')) return

      const marked = target.closest('[data-cms-key]')
      if (marked?.getAttribute('data-cms-key')) {
        const key = marked.getAttribute('data-cms-key')
        console.info('[CMS preview] click data-cms-key:', key)
        event.preventDefault()
        event.stopPropagation()
        window.getSelection?.()?.removeAllRanges()
        selectKey(key)
        return
      }

      const key = matchFieldKey(target, fieldsRef.current)
      if (key) {
        console.info('[CMS preview] click matched text:', key, 'from', (target.textContent || '').slice(0, 40))
        event.preventDefault()
        event.stopPropagation()
        window.getSelection?.()?.removeAllRanges()
        selectKey(key)
        return
      }

      if (target.closest('.kb-stat, .kb-stat-value, .kb-stats')) {
        console.error('[CMS preview] clicked stats but NO field matched', {
          text: (target.textContent || '').slice(0, 80),
          className: target.className,
          fields: fieldsRef.current.filter((f) => String(f.key || '').includes('stat_')).map((f) => ({
            key: f.key,
            value: f.value,
          })),
        })
      }

      if (target.closest('a, button')) {
        event.preventDefault()
        event.stopPropagation()
      }
    }

    document.addEventListener('click', onClick, true)
    document.addEventListener('mouseup', onClick, true)
    const reportHeight = () => {
      window.parent.postMessage(
        { type: 'CMS_HEIGHT', height: Math.max(document.documentElement.scrollHeight, document.body.scrollHeight) },
        '*',
      )
    }
    const ro = new ResizeObserver(reportHeight)
    ro.observe(document.body)
    window.addEventListener('load', reportHeight)
    return () => {
      document.removeEventListener('click', onClick, true)
      document.removeEventListener('mouseup', onClick, true)
      window.removeEventListener('load', reportHeight)
      ro.disconnect()
    }
  }, [])

  if (!Page) {
    return (
      <div style={{ padding: 48, fontFamily: 'Inter, sans-serif', color: '#64748b' }}>
        This shared block has no live site page.
      </div>
    )
  }

  return (
    <CmsProvider injectedContent={content} injectedLocale={locale} preview={preview}>
      <MemoryRouter initialEntries={[path]} key={`${slug}:${path}`}>
        <div className="cms-preview">
          <Page />
        </div>
      </MemoryRouter>
    </CmsProvider>
  )
}

createRoot(document.getElementById('root')).render(<PreviewApp />)
