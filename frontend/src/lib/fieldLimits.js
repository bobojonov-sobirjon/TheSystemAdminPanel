/**
 * Character limits by CMS field role — tuned so long copy cannot break card/hero layouts.
 * More specific patterns win first.
 */
const RULES = [
  { test: /(btn_|_btn$|button|actions\.(apply|hire)|cta\.btn)/, max: 36, label: 'Button' },
  { test: /(pill|eyebrow|badge|kicker|chip|tag_label)/, max: 55, label: 'Eyebrow / pill' },
  { test: /(stat_.*_(value|number|suffix|prefix)|_number$|kb-stat)/, max: 12, label: 'Stat number' },
  { test: /stat_.*_line/, max: 42, label: 'Stat label' },
  { test: /nav\.|menu\.|home_label|footer\.(privacy|terms)/, max: 40, label: 'Nav / link' },
  { test: /hero\.title_accent|title_accent|title_line_2/, max: 48, label: 'Title accent' },
  { test: /hero\.title$|\.title_line_1$/, max: 56, label: 'Hero title' },
  { test: /item_\d+_title|card_.*_title|hero_cards\.item_\d+_title/, max: 52, label: 'Card title' },
  { test: /section_title|section_heading|content\.(why|inside|journey)_title/, max: 72, label: 'Section title' },
  { test: /(faq_.*_q|_question$)/, max: 100, label: 'FAQ question' },
  { test: /(faq_.*_a|_answer$)/, max: 280, label: 'FAQ answer' },
  { test: /item_\d+_text|hero_cards\.item_\d+_text|card_.*_text|card_.*_body/, max: 120, label: 'Card text' },
  { test: /(subtitle|section_subtitle|hero\.subtitle|description|body|lead)/, max: 200, label: 'Subtitle' },
  { test: /copyright/, max: 120, label: 'Copyright' },
]

const DEFAULT_TEXT = 80
const DEFAULT_TEXTAREA = 240

/**
 * @param {{ key?: string, field_key?: string, field_type?: string, type?: string }} field
 * @returns {{ max: number, label: string }}
 */
export function getFieldCharLimit(field) {
  const key = String(field?.key || field?.field_key || '').toLowerCase()
  const type = String(field?.field_type || field?.type || 'text').toLowerCase()

  for (const rule of RULES) {
    if (rule.test.test(key)) return { max: rule.max, label: rule.label }
  }

  if (type === 'textarea') return { max: DEFAULT_TEXTAREA, label: 'Long text' }
  return { max: DEFAULT_TEXT, label: 'Short text' }
}

export function countChars(value) {
  return Array.from(String(value ?? '')).length
}

export function isOverCharLimit(field, value) {
  const { max } = getFieldCharLimit(field)
  return countChars(value) > max
}
