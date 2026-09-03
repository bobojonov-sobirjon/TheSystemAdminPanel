import { createContext, useContext } from 'react'
import { isStaticField, staticButton } from '../../constants/staticUi.js'

const CanvasCtx = createContext({ locale: 'en', pageSlug: '', section: null })

export function groupIndexed(fields, prefix) {
  const map = new Map()
  fields.forEach((field) => {
    const match = field.field_key.match(new RegExp(`^${prefix}_(\\d+)_(.+)$`))
    if (!match) return
    const index = Number(match[1])
    if (!map.has(index)) map.set(index, { index })
    map.get(index)[match[2]] = field
  })
  return [...map.values()].sort((a, b) => a.index - b.index)
}

export function fieldMap(fields) {
  return Object.fromEntries(fields.map((f) => [f.field_key, f]))
}

export function Editable({ field, as: Tag = 'span', className = '', selectedId, onSelect, children }) {
  const { locale, pageSlug, section } = useContext(CanvasCtx)
  if (!field) return null
  if (isStaticField(field, section, pageSlug)) {
    const text = children ?? staticButton(locale, field.fallback_value || field.value || field.label)
    return <Tag className={className}>{text}</Tag>
  }
  const selected = selectedId === field.id
  return (
    <Tag
      className={`editable ${selected ? 'is-selected' : ''} ${field.is_fallback ? 'is-fallback' : ''} ${className}`}
      onClick={(e) => {
        e.stopPropagation()
        onSelect(field)
      }}
    >
      {children ?? field.value ?? field.label}
    </Tag>
  )
}

export default function PageCanvas({ page, selectedId, onSelect, locale = 'en' }) {
  if (!page) return null

  return (
    <div className="canvas-page rounded-[28px] overflow-hidden">
      <div className="px-8 py-5 border-b border-[#eef2f8] flex items-center justify-between bg-white">
        <div>
          <p className="text-[11px] font-bold tracking-[0.16em] text-primary uppercase">Live preview</p>
          <p className="text-sm text-slate-500">{page.path}</p>
        </div>
        <span className="text-[11px] font-semibold text-slate-400">Click a main text to edit · buttons & forms stay static</span>
      </div>
      <div className="bg-white" onClick={() => onSelect(null)}>
        {page.sections.map((section) => (
          <SectionPreview
            key={section.id}
            section={section}
            selectedId={selectedId}
            onSelect={onSelect}
            locale={locale}
            pageSlug={page.slug}
          />
        ))}
      </div>
    </div>
  )
}

function SectionPreview({ section, selectedId, onSelect, locale, pageSlug }) {
  const fields = fieldMap(section.fields)
  const props = { fields, selectedId, onSelect, section }

  return (
    <CanvasCtx.Provider value={{ locale, pageSlug, section }}>
      <section className="px-8 py-10 border-b border-[#f3f6fb] last:border-0">
        <p className="text-[10px] font-bold tracking-[0.16em] text-slate-400 uppercase mb-5">{section.title}</p>
        {section.kind === 'hero' && <HeroBlock {...props} />}
        {section.kind === 'stats' && <StatsBlock {...props} />}
        {section.kind === 'cards' && <CardsBlock {...props} />}
        {section.kind === 'faq' && <FaqBlock {...props} />}
        {section.kind === 'cta' && <CtaBlock {...props} />}
        {section.kind === 'steps' && <CardsBlock {...props} />}
        {section.kind === 'split' && <SplitBlock {...props} />}
        {section.kind === 'nav' && <NavBlock {...props} />}
        {section.kind === 'form' && <FormBlock {...props} />}
        {!['hero', 'stats', 'cards', 'faq', 'cta', 'steps', 'split', 'nav', 'form'].includes(section.kind) && (
          <GenericBlock {...props} />
        )}
      </section>
    </CanvasCtx.Provider>
  )
}

function HeroBlock({ fields, selectedId, onSelect }) {
  return (
    <div className="max-w-2xl">
      <Editable field={fields.pill} className="kb-pill" selectedId={selectedId} onSelect={onSelect}>
        <span className="kb-pill-dot" />
        {fields.pill?.value}
      </Editable>
      <h1 className="mt-5 font-serif text-[2.4rem] leading-[1.15] text-navy font-bold tracking-tight">
        <Editable field={fields.title} as="span" className="block" selectedId={selectedId} onSelect={onSelect} />
        <Editable
          field={fields.title_accent}
          as="span"
          className="block text-primary"
          selectedId={selectedId}
          onSelect={onSelect}
        />
      </h1>
      <Editable
        field={fields.subtitle}
        as="p"
        className="mt-4 text-[15px] text-slate-500 leading-relaxed"
        selectedId={selectedId}
        onSelect={onSelect}
      />
      <Editable
        field={fields.subtitle_2}
        as="p"
        className="mt-2 text-[15px] text-slate-500 leading-relaxed"
        selectedId={selectedId}
        onSelect={onSelect}
      />
      <div className="mt-6 flex flex-wrap gap-3">
        <Editable field={fields.btn_primary} className="hire-btn" selectedId={selectedId} onSelect={onSelect} />
        <Editable field={fields.btn_secondary} className="kb-btn-ghost" selectedId={selectedId} onSelect={onSelect} />
      </div>
    </div>
  )
}

function StatsBlock({ section, selectedId, onSelect }) {
  const stats = groupIndexed(section.fields, 'stat')
  return (
    <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
      {stats.map((stat) => (
        <div key={stat.index} className="rounded-2xl border border-[#e8eef7] p-4">
          <div className="text-2xl font-semibold text-navy">
            <Editable field={stat.value} selectedId={selectedId} onSelect={onSelect} />
            <Editable field={stat.suffix} selectedId={selectedId} onSelect={onSelect} />
          </div>
          <Editable field={stat.line1} as="p" className="mt-1 text-sm font-medium" selectedId={selectedId} onSelect={onSelect} />
          <Editable field={stat.line2} as="p" className="text-xs text-slate-500" selectedId={selectedId} onSelect={onSelect} />
        </div>
      ))}
    </div>
  )
}

function CardsBlock({ fields, section, selectedId, onSelect }) {
  const items = groupIndexed(section.fields, 'item')
  return (
    <div>
      <Editable
        field={fields.section_title || fields.why_title || fields.popular_title || fields.learn_title || Object.values(fields).find((f) => f.field_key.endsWith('_title') && !f.field_key.startsWith('item_'))}
        as="h2"
        className="font-serif text-2xl text-navy font-bold"
        selectedId={selectedId}
        onSelect={onSelect}
      />
      <Editable
        field={fields.section_subtitle}
        as="p"
        className="mt-2 text-sm text-slate-500 max-w-2xl"
        selectedId={selectedId}
        onSelect={onSelect}
      />
      <HeadingFields fields={fields} selectedId={selectedId} onSelect={onSelect} />
      {items.length > 0 && (
        <div className="mt-6 grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {items.map((item) => (
            <article key={item.index} className="rounded-2xl border border-[#e8eef7] p-4 bg-[#fbfcff]">
              <Editable field={item.title || item.label} as="h3" className="font-semibold text-navy" selectedId={selectedId} onSelect={onSelect} />
              <Editable field={item.text || item.description} as="p" className="mt-1.5 text-sm text-slate-500" selectedId={selectedId} onSelect={onSelect} />
            </article>
          ))}
        </div>
      )}
    </div>
  )
}

function HeadingFields({ fields, selectedId, onSelect }) {
  const extras = Object.values(fields).filter(
    (f) =>
      !f.field_key.startsWith('item_') &&
      !['section_title', 'section_subtitle', 'learn_more'].includes(f.field_key) &&
      (f.field_key.endsWith('_title') || f.field_key.endsWith('_label')),
  )
  if (!extras.length) return null
  return (
    <div className="mt-4 flex flex-wrap gap-2">
      {extras.map((field) => (
        <Editable
          key={field.id}
          field={field}
          className="px-3 py-1.5 rounded-full bg-primary-light text-primary text-xs font-semibold"
          selectedId={selectedId}
          onSelect={onSelect}
        />
      ))}
    </div>
  )
}

function FaqBlock({ fields, section, selectedId, onSelect }) {
  const faqs = groupIndexed(section.fields, 'faq')
  return (
    <div>
      <Editable field={fields.section_title || fields.welcome} as="h2" className="font-serif text-2xl text-navy font-bold" selectedId={selectedId} onSelect={onSelect} />
      <div className="mt-5 space-y-2">
        {faqs.map((faq) => (
          <div key={faq.index} className="rounded-2xl border border-[#e8eef7] px-4 py-3">
            <Editable field={faq.q} as="p" className="font-semibold text-navy" selectedId={selectedId} onSelect={onSelect} />
            <Editable field={faq.a} as="p" className="mt-1 text-sm text-slate-500" selectedId={selectedId} onSelect={onSelect} />
          </div>
        ))}
      </div>
      <GenericBlock fields={fields} selectedId={selectedId} onSelect={onSelect} skip={new Set(['section_title', ...section.fields.filter((f) => f.field_key.startsWith('faq_')).map((f) => f.field_key)])} />
    </div>
  )
}

function CtaBlock({ fields, section, selectedId, onSelect }) {
  const trusts = Object.values(fields).filter((f) => f.field_key.startsWith('trust_'))
  return (
    <div className="rounded-[24px] bg-[#0c1730] text-white px-8 py-10">
      <Editable field={fields.title} as="h2" className="font-serif text-3xl font-bold" selectedId={selectedId} onSelect={onSelect} />
      <Editable field={fields.subtitle || fields.mission} as="p" className="mt-3 text-white/70 max-w-xl" selectedId={selectedId} onSelect={onSelect} />
      <div className="mt-6 flex flex-wrap gap-3">
        <Editable field={fields.btn_primary || fields.subscribe_btn} className="hire-btn" selectedId={selectedId} onSelect={onSelect} />
        <Editable field={fields.btn_secondary} className="kb-btn-ghost !text-navy" selectedId={selectedId} onSelect={onSelect} />
      </div>
      {trusts.length > 0 && (
        <div className="mt-5 flex flex-wrap gap-3 text-sm text-white/80">
          {trusts.map((field) => (
            <Editable key={field.id} field={field} selectedId={selectedId} onSelect={onSelect} />
          ))}
        </div>
      )}
      <GenericBlock
        fields={fields}
        selectedId={selectedId}
        onSelect={onSelect}
        skip={new Set(['title', 'subtitle', 'mission', 'btn_primary', 'btn_secondary', 'subscribe_btn', ...trusts.map((f) => f.field_key)])}
      />
    </div>
  )
}

function SplitBlock({ fields, section, selectedId, onSelect }) {
  const bizItems = groupPrefixed(section.fields, 'biz_item')
  const proItems = groupPrefixed(section.fields, 'pro_item')
  return (
    <div>
      <Editable field={fields.section_title} as="h2" className="font-serif text-2xl text-navy font-bold text-center" selectedId={selectedId} onSelect={onSelect} />
      <Editable field={fields.section_subtitle} as="p" className="mt-2 text-sm text-slate-500 text-center" selectedId={selectedId} onSelect={onSelect} />
      <div className="mt-8 grid lg:grid-cols-2 gap-4">
        <JourneyCard
          title={fields.biz_title}
          subtitle={fields.biz_subtitle}
          link={fields.biz_link}
          items={bizItems}
          selectedId={selectedId}
          onSelect={onSelect}
          tone="blue"
        />
        <JourneyCard
          title={fields.pro_title}
          subtitle={fields.pro_subtitle}
          link={fields.pro_link}
          items={proItems}
          selectedId={selectedId}
          onSelect={onSelect}
          tone="green"
        />
      </div>
    </div>
  )
}

function groupPrefixed(fields, prefix) {
  const map = new Map()
  fields.forEach((field) => {
    const match = field.field_key.match(new RegExp(`^${prefix}_(\\d+)_(.+)$`))
    if (!match) return
    const index = Number(match[1])
    if (!map.has(index)) map.set(index, { index })
    map.get(index)[match[2]] = field
  })
  return [...map.values()].sort((a, b) => a.index - b.index)
}

function JourneyCard({ title, subtitle, link, items, selectedId, onSelect, tone }) {
  const border = tone === 'green' ? 'border-emerald-100' : 'border-blue-100'
  const bg = tone === 'green' ? 'bg-emerald-50/50' : 'bg-blue-50/50'
  return (
    <article className={`rounded-[24px] border ${border} ${bg} p-6`}>
      <Editable field={title} as="h3" className="font-serif text-xl font-bold text-navy" selectedId={selectedId} onSelect={onSelect} />
      <Editable field={subtitle} as="p" className="mt-1 text-sm text-slate-500" selectedId={selectedId} onSelect={onSelect} />
      <div className="mt-5 space-y-3">
        {items.map((item) => (
          <div key={item.index} className="bg-white rounded-xl p-3 border border-white/80">
            <Editable field={item.title} as="p" className="font-semibold text-sm" selectedId={selectedId} onSelect={onSelect} />
            <Editable field={item.text} as="p" className="text-xs text-slate-500 mt-0.5" selectedId={selectedId} onSelect={onSelect} />
          </div>
        ))}
      </div>
      <Editable field={link} as="p" className="mt-5 text-sm font-semibold text-primary" selectedId={selectedId} onSelect={onSelect} />
    </article>
  )
}

function NavBlock({ section, selectedId, onSelect }) {
  const items = groupIndexed(section.fields, 'item')
  const singles = section.fields.filter((f) => !f.field_key.startsWith('item_'))
  return (
    <div>
      {singles.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-4">
          {singles.map((field) => (
            <Editable
              key={field.id}
              field={field}
              className="px-3 py-2 rounded-xl border border-[#e8eef7] text-sm font-medium"
              selectedId={selectedId}
              onSelect={onSelect}
            />
          ))}
        </div>
      )}
      <div className="grid sm:grid-cols-2 gap-2">
        {items.map((item) => (
          <div key={item.index} className="rounded-xl border border-[#e8eef7] px-4 py-3">
            <Editable field={item.label || item.title} as="p" className="font-semibold text-navy" selectedId={selectedId} onSelect={onSelect} />
            <Editable field={item.text || item.description} as="p" className="text-sm text-slate-500" selectedId={selectedId} onSelect={onSelect} />
          </div>
        ))}
      </div>
    </div>
  )
}

function FormBlock({ section, selectedId, onSelect }) {
  return (
    <div className="rounded-[24px] border border-[#e8eef7] p-6 bg-[#fbfcff] space-y-3">
      {section.fields.map((field) => (
        <div key={field.id}>
          <p className="text-[11px] text-slate-400 mb-1">{field.label}</p>
          <Editable field={field} as="p" className="font-medium text-navy" selectedId={selectedId} onSelect={onSelect} />
        </div>
      ))}
    </div>
  )
}

function GenericBlock({ fields, selectedId, onSelect, skip = new Set() }) {
  const list = Object.values(fields).filter((f) => !skip.has(f.field_key))
  if (!list.length) return null
  return (
    <div className="mt-4 grid sm:grid-cols-2 gap-3">
      {list.map((field) => (
        <div key={field.id} className="rounded-xl border border-[#eef2f8] p-3">
          <p className="text-[10px] uppercase tracking-wide text-slate-400 mb-1">{field.label}</p>
          <Editable field={field} as="p" className="text-sm text-navy" selectedId={selectedId} onSelect={onSelect} />
        </div>
      ))}
    </div>
  )
}
