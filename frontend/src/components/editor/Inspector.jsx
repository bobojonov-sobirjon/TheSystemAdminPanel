import { useEffect, useMemo, useRef } from 'react'
import { Languages } from 'lucide-react'
import { isStaticField } from '@site/lib/cmsEdit.js'
import { countChars, getFieldCharLimit } from '../../lib/fieldLimits.js'

function fieldKey(section, field) {
  return `${section.key}.${field.field_key}`
}

export default function Inspector({
  page,
  field,
  locale,
  locales,
  values,
  saving,
  onChange,
  onSelect,
  onLocale,
}) {
  const enabled = (locales || []).filter((item) => item.is_enabled)
  const sections = page?.sections || []
  const selectedRef = useRef(null)

  useEffect(() => {
    selectedRef.current?.scrollIntoView({ block: 'nearest' })
  }, [field?.id])

  const limit = useMemo(() => (field ? getFieldCharLimit(field) : null), [field])
  const activeValue = values[locale] ?? ''
  const activeLen = countChars(activeValue)
  const overLimit = Boolean(limit && activeLen > limit.max)

  return (
    <div className="h-full flex flex-col min-h-0">
      <div className="px-4 py-3 border-b border-[#e8eef7] shrink-0">
        <p className="text-[11px] font-bold tracking-[0.16em] text-primary uppercase">CMS panel</p>
        <p className="mt-1 text-sm font-semibold text-navy truncate">{page?.title || 'Page fields'}</p>
        <p className="text-[11px] text-slate-400 mt-0.5">Click a card title or text on the page. Scroll this list for every section.</p>
      </div>

      <div className="flex-1 min-h-0 overflow-auto px-3 py-3 space-y-4">
        {sections.map((section) => {
          const items = (section.fields || []).filter((item) => !isStaticField(item, section, page?.slug))
          if (!items.length) return null
          return (
            <div key={section.id}>
              <p className="px-1 mb-1.5 text-[10px] font-bold tracking-[0.14em] text-slate-400 uppercase">
                {section.title}
              </p>
              <div className="space-y-1">
                {items.map((item) => {
                  const selected = field?.id === item.id
                  return (
                    <button
                      key={item.id}
                      type="button"
                      ref={selected ? selectedRef : null}
                      onClick={() => {
                        const key = fieldKey(section, item)
                        console.info('[CMS panel] list select:', key, item.label)
                        onSelect({ ...item, key, section_key: section.key })
                      }}
                      className={`w-full text-left rounded-xl px-3 py-2.5 border transition-colors ${
                        selected
                          ? 'border-primary bg-primary-light/60 shadow-sm'
                          : 'border-transparent bg-slate-50 hover:bg-slate-100'
                      }`}
                    >
                      <span className="block text-[13px] font-semibold text-navy">{item.label}</span>
                      <span className="block text-[11px] text-slate-500 truncate mt-0.5">
                        {item.value || item.fallback_value || item.field_key}
                      </span>
                    </button>
                  )
                })}
              </div>
            </div>
          )
        })}
      </div>

      <div className="shrink-0 border-t border-[#e8eef7] p-4 bg-white">
        {!field ? (
          <div className="text-center py-4">
            <div className="w-10 h-10 mx-auto rounded-2xl bg-primary-light text-primary grid place-items-center">
              <Languages className="w-4 h-4" />
            </div>
            <p className="mt-3 text-sm font-semibold text-navy">No field selected</p>
            <p className="mt-1 text-xs text-slate-500 leading-relaxed">
              Click a field in this list or a text on the live preview.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            <div>
              <p className="text-[11px] font-bold tracking-[0.16em] text-primary uppercase">Edit text</p>
              <h3 className="mt-1 font-semibold text-navy">{field.label}</h3>
              <p className="text-xs text-slate-400 mt-0.5 font-mono">{field.key || field.field_key}</p>
            </div>

            <div className="flex gap-1 p-1 rounded-xl bg-slate-100">
              {enabled.map((loc) => (
                <button
                  key={loc.code}
                  type="button"
                  onClick={() => onLocale(loc.code)}
                  className={`flex-1 h-8 rounded-lg text-xs font-semibold ${
                    locale === loc.code ? 'bg-white text-navy shadow-sm' : 'text-slate-500'
                  }`}
                >
                  {loc.short_label}
                  {loc.is_default ? ' · default' : ''}
                </button>
              ))}
            </div>

            {enabled.map((loc) => {
              const value = values[loc.code] ?? ''
              const len = countChars(value)
              const locOver = limit ? len > limit.max : false
              return (
                <label key={loc.code} className={locale === loc.code ? 'block' : 'hidden'}>
                  <span className="block text-[13px] font-semibold text-[#1e293b] mb-1.5">{loc.label}</span>
                  {field.field_type === 'textarea' ? (
                    <textarea
                      className={`textarea min-h-[120px] ${locOver ? '!border-red-400 !ring-2 !ring-red-100' : ''}`}
                      value={value}
                      onChange={(e) => onChange(loc.code, e.target.value)}
                      placeholder={loc.code === 'ru' ? 'Введите текст на русском' : 'Write English copy'}
                      aria-invalid={locOver}
                    />
                  ) : (
                    <input
                      className={`input ${locOver ? '!border-red-400 !ring-2 !ring-red-100' : ''}`}
                      value={value}
                      onChange={(e) => onChange(loc.code, e.target.value)}
                      placeholder={loc.code === 'ru' ? 'Введите текст на русском' : 'Write English copy'}
                      aria-invalid={locOver}
                    />
                  )}
                  {limit && locale === loc.code ? (
                    <div className="mt-1.5 flex items-start justify-between gap-3">
                      <p className={`text-[11px] leading-snug ${locOver ? 'text-red-600 font-semibold' : 'text-slate-400'}`}>
                        {locOver
                          ? `Too long for layout (${limit.label}). Remove ${len - limit.max} character${len - limit.max === 1 ? '' : 's'}.`
                          : `${limit.label} limit · keeps the design intact`}
                      </p>
                      <p className={`shrink-0 text-[11px] font-semibold tabular-nums ${
                        locOver ? 'text-red-600' : len > limit.max * 0.9 ? 'text-amber-600' : 'text-slate-400'
                      }`}>
                        {len}/{limit.max}
                      </p>
                    </div>
                  ) : null}
                </label>
              )
            })}

            <p className={`text-[11px] ${overLimit ? 'text-red-600 font-medium' : 'text-slate-400'}`}>
              {overLimit
                ? 'Draft not saved — shorten the text first.'
                : saving
                  ? 'Saving draft…'
                  : 'Draft saves automatically. Publish to push live.'}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
