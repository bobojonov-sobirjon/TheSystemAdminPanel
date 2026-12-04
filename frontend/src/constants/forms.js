export const FORM_TYPES = [
  { id: 'hire', label: 'Hire Remote Talent', short: 'Hiring Request' },
  { id: 'apply', label: 'Apply for Jobs', short: 'Candidate Application' },
  { id: 'contact', label: 'Contact', short: 'Contact Form' },
  { id: 'partner', label: 'Partner', short: 'Partner Inquiry' },
  { id: 'dispatch', label: 'Dispatch', short: 'Dispatch Request' },
  { id: 'home_service', label: 'Home Service', short: 'Home Service' },
  { id: 'book_call', label: 'Book a Call', short: 'Book a Call' },
  { id: 'newsletter', label: 'Newsletter', short: 'Newsletter' },
]

export const FORM_PIPELINES = {
  apply: [
    { id: 'new', label: 'New' },
    { id: 'screening', label: 'Screening' },
    { id: 'interview', label: 'Interview' },
    { id: 'hired', label: 'Hired' },
    { id: 'rejected', label: 'Rejected' },
    { id: 'read', label: 'Archived' },
  ],
  hire: [
    { id: 'new', label: 'New' },
    { id: 'shortlist', label: 'Shortlist' },
    { id: 'interview', label: 'Interview' },
    { id: 'placed', label: 'Placed' },
    { id: 'declined', label: 'Declined' },
    { id: 'read', label: 'Archived' },
  ],
  default: [
    { id: 'new', label: 'New' },
    { id: 'read', label: 'Read' },
  ],
}

export function formPipeline(type) {
  return FORM_PIPELINES[type] || FORM_PIPELINES.default
}

export function statusLabel(type, status) {
  const item = formPipeline(type).find((entry) => entry.id === status)
  return item?.label || status || '—'
}

export function formTypeById(id) {
  return FORM_TYPES.find((item) => item.id === id) || null
}

export function formatRecordId(row) {
  const year = String(row.created_at || '').slice(0, 4) || '2026'
  return `TS-${year}-${String(row.id).padStart(7, '0')}`
}

export function splitDateTime(iso) {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return { date: '—', time: '', stamp: '—' }
  return {
    date: date.toLocaleDateString('en-US', { month: '2-digit', day: '2-digit', year: 'numeric' }),
    time: date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }),
    stamp: date.toLocaleString('en-US', {
      month: '2-digit',
      day: '2-digit',
      year: 'numeric',
      hour: 'numeric',
      minute: '2-digit',
    }),
  }
}

export function payloadGet(payload, keys) {
  const data = payload || {}
  for (const key of keys) {
    const value = data[key]
    if (Array.isArray(value) && value[0]) return String(value[0])
    if (value && typeof value === 'object') {
      return value.name || value.filename || ''
    }
    if (value !== undefined && value !== null && value !== '') return String(value)
  }
  return ''
}

export function consentYes(payload, key) {
  const value = payloadGet(payload, [key])
  if (!value) return false
  const text = String(value).trim().toLowerCase()
  return text !== 'false' && text !== 'no' && text !== '0'
}

export function sourcePage(payload) {
  const raw = payloadGet(payload, ['page_url', 'page', 'source', 'path'])
  if (!raw) return ''
  try {
    if (raw.startsWith('http')) return new URL(raw).pathname || raw
  } catch {
    return raw
  }
  return raw
}

const FIELD_LABELS = {
  fullName: 'Full name',
  full_name: 'Full name',
  name: 'Full name',
  contactPerson: 'Contact person',
  email: 'Email',
  workEmail: 'Email',
  phone: 'Phone',
  company: 'Company',
  companyName: 'Company',
  organization: 'Organization',
  jobTitle: 'Job title',
  jobId: 'Job ID',
  jobType: 'Job type',
  location: 'Location',
  employmentType: 'Employment type',
  website: 'Website',
  industry: 'Industry',
  companySize: 'Company size',
  countryTimezone: 'Time zone',
  timeZone: 'Time zone',
  timezone: 'Time zone',
  role: 'Role',
  roles: 'Roles',
  headcount: 'Headcount',
  seniority: 'Seniority',
  startDate: 'Start date',
  workingSchedule: 'Working schedule',
  tzOverlap: 'Time zone overlap',
  requiredLanguages: 'Required languages',
  responsibilities: 'Responsibilities',
  skills: 'Skills',
  tools: 'Tools',
  budget: 'Budget',
  contractDuration: 'Contract duration',
  urgency: 'Urgency',
  onboarding: 'Onboarding',
  notes: 'Notes',
  attachment: 'Attachment',
  country: 'Country',
  city: 'City',
  linkedin: 'LinkedIn',
  languages: 'Languages',
  englishLevel: 'English level',
  russianLevel: 'Russian level',
  additionalLanguages: 'Additional languages',
  experience: 'Experience',
  recentPosition: 'Recent position',
  education: 'Education',
  laptop: 'Laptop',
  internet: 'Internet',
  schedule: 'Schedule',
  salary: 'Salary',
  resume: 'Resume',
  portfolio: 'Portfolio',
  audioIntro: 'Audio intro',
  videoIntro: 'Video intro',
  inquiryType: 'Inquiry type',
  inquiry: 'Inquiry',
  subject: 'Subject',
  preferredContact: 'Preferred contact',
  method: 'Contact method',
  message: 'Message',
  partnerType: 'Partner type',
  candidatesPerMonth: 'Candidates / month',
  focusArea: 'Focus area',
  english: 'English',
  goals: 'Goals',
  type: 'Type',
  region: 'Region',
  mcDot: 'MC / DOT',
  location: 'Location',
  fleetType: 'Fleet type',
  truckCount: 'Truck count',
  equipment: 'Equipment',
  lanes: 'Lanes',
  avoidStates: 'Avoid states',
  deadhead: 'Deadhead',
  rpm: 'RPM',
  services: 'Services',
  hasDispatcher: 'Has dispatcher',
  timeline: 'Timeline',
  factoring: 'Factoring',
  serviceArea: 'Service area',
  serviceTypes: 'Service types',
  category: 'Category',
  technicians: 'Technicians',
  officeSize: 'Office size',
  supportTypes: 'Support types',
  teamType: 'Team type',
  afterHours: 'After hours',
  intake: 'Intake',
  coverage: 'Coverage',
  crm: 'CRM',
  phones: 'Phones',
  need: 'Need',
  teamSize: 'Team size',
  discussion: 'Discussion',
  length: 'Call length',
  topic: 'Topic',
  page_url: 'Source page',
}

const FILE_KEYS = new Set(['attachment', 'resume'])

const HIDDEN_KEYS = new Set([
  'consentCall',
  'consentSms',
  'consentTerms',
  'consentPolicy',
  'page_url',
  'page',
  'source',
  'path',
  'fullName',
  'full_name',
  'name',
  'email',
  'workEmail',
  'company',
  'companyName',
  'organization',
  'phone',
])

const WIDE_KEYS = new Set([
  'notes',
  'message',
  'responsibilities',
  'skills',
  'discussion',
  'goals',
  'tools',
  'lanes',
])

export function fieldLabel(key) {
  if (FIELD_LABELS[key]) return FIELD_LABELS[key]
  return String(key)
    .replace(/_/g, ' ')
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replace(/^\w/, (c) => c.toUpperCase())
}

export function displayValue(value) {
  if (value === true || value === 'on' || value === 'true') return 'Yes'
  if (value === false || value === 'no') return 'No'
  if (Array.isArray(value)) {
    const text = value.filter(Boolean).join(', ')
    return text || '—'
  }
  if (value && typeof value === 'object') {
    return value.name || value.filename || '—'
  }
  if (value === undefined || value === null || value === '') return '—'
  return String(value)
}

export function fileMeta(value) {
  if (value && typeof value === 'object' && !Array.isArray(value) && (value.name || value.stored || value.content_base64)) {
    return {
      name: value.name || value.filename || 'File',
      stored: value.stored || '',
      size: Number(value.size) || 0,
      content_base64: value.content_base64 || '',
    }
  }
  if (typeof value === 'string' && /\.\w{2,5}$/.test(value.trim())) {
    return { name: value.trim(), stored: '', size: 0, content_base64: '' }
  }
  return null
}

export function extraFields(payload = {}, usedKeys = new Set()) {
  return Object.entries(payload)
    .filter(([key, value]) => !HIDDEN_KEYS.has(key) && !usedKeys.has(key) && value !== undefined && value !== null && value !== '')
    .map(([key, value]) => ({
      key,
      label: fieldLabel(key),
      value: displayValue(value),
      raw: value,
      file: FILE_KEYS.has(key) || Boolean(fileMeta(value)?.stored),
      wide: WIDE_KEYS.has(key) || String(displayValue(value)).length > 80,
    }))
}

export function schemaUsedKeys(schema) {
  const keys = new Set(['locale'])
  const lists = [schema.profile, schema.consent, ...(schema.sections || []).map((section) => section.fields)]
  lists.forEach((list) => {
    (list || []).forEach((item) => {
      keys.add(item.key)
      ;(item.keys || []).forEach((key) => keys.add(key))
    })
  })
  return keys
}

function field(key, label, extra = {}) {
  return { key, label, ...extra }
}

export const FORM_SCHEMAS = {
  hire: {
    profileTitle: 'Company & contact',
    profileHint: 'Fields from the Hire Remote Talent form.',
    profile: [
      field('contactPerson', 'Contact person', { row: 'full_name' }),
      field('jobTitle', 'Job title'),
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('company', 'Company name', { row: 'company' }),
      field('website', 'Website'),
      field('industry', 'Industry'),
      field('companySize', 'Company size'),
      field('countryTimezone', 'Country / time zone', { keys: ['countryTimezone', 'timezone'] }),
    ],
    copy: [
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
    ],
    sections: [
      {
        title: 'Selected opening',
        fields: [
          field('jobTitle', 'Job listing', { keys: ['jobTitle'] }),
          field('jobId', 'Job ID'),
          field('jobType', 'Job type'),
          field('location', 'Listing location'),
          field('employmentType', 'Listing employment'),
        ],
      },
      {
        title: 'Role requirements',
        fields: [
          field('role', 'Role needed', { keys: ['role', 'roles'] }),
          field('headcount', 'Professionals needed'),
          field('seniority', 'Seniority level'),
          field('employmentType', 'Employment type'),
          field('startDate', 'Preferred start date'),
          field('workingSchedule', 'Working schedule'),
          field('tzOverlap', 'Time zone overlap'),
          field('requiredLanguages', 'Required languages'),
          field('responsibilities', 'Main responsibilities', { wide: true }),
          field('skills', 'Required skills', { wide: true }),
          field('tools', 'Tools / systems', { wide: true }),
        ],
      },
      {
        title: 'Budget & notes',
        fields: [
          field('budget', 'Budget'),
          field('contractDuration', 'Contract duration'),
          field('urgency', 'Urgency'),
          field('onboarding', 'Onboarding'),
          field('notes', 'Notes', { wide: true }),
          field('attachment', 'Attachment', { file: true }),
        ],
      },
    ],
    consent: [
      field('consentCall', 'Phone calls', { consent: true }),
      field('consentSms', 'SMS', { consent: true }),
      field('consentTerms', 'Privacy & terms', { consent: true }),
      field('consentPolicy', 'Privacy policy', { consent: true }),
    ],
    table: [
      { type: 'person', label: 'Contact person', nameKey: 'contactPerson', emailKey: 'email' },
      { type: 'text', label: 'Company', keys: ['company'] },
      { type: 'text', label: 'Opening', keys: ['jobTitle'] },
      { type: 'text', label: 'Role needed', keys: ['role', 'roles'] },
      { type: 'text', label: 'Headcount', keys: ['headcount'] },
      { type: 'text', label: 'Seniority', keys: ['seniority'] },
      { type: 'text', label: 'Phone', keys: ['phone'] },
      { type: 'text', label: 'Urgency', keys: ['urgency'] },
    ],
  },
  apply: {
    profileTitle: 'Candidate',
    profileHint: 'Fields from the Apply for Jobs form.',
    profile: [
      field('fullName', 'Full name', { row: 'full_name' }),
      field('email', 'Email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('country', 'Country'),
      field('city', 'City'),
      field('linkedin', 'LinkedIn'),
    ],
    copy: [
      field('email', 'Email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('linkedin', 'LinkedIn'),
    ],
    sections: [
      {
        title: 'Selected opening',
        fields: [
          field('jobTitle', 'Job listing', { keys: ['jobTitle'] }),
          field('jobId', 'Job ID'),
          field('jobType', 'Job type'),
          field('location', 'Listing location'),
          field('employmentType', 'Listing employment'),
        ],
      },
      {
        title: 'Role & skills',
        fields: [
          field('role', 'Desired role'),
          field('languages', 'Languages'),
          field('englishLevel', 'English level'),
          field('russianLevel', 'Russian level'),
          field('additionalLanguages', 'Additional languages'),
          field('experience', 'Experience'),
          field('recentPosition', 'Recent position'),
          field('education', 'Education'),
          field('skills', 'Skills', { wide: true }),
          field('tools', 'Tools', { wide: true }),
        ],
      },
      {
        title: 'Work setup',
        fields: [
          field('laptop', 'Laptop'),
          field('internet', 'Internet'),
          field('schedule', 'Schedule'),
          field('timezone', 'Time zone'),
          field('salary', 'Salary'),
        ],
      },
      {
        title: 'Files & intro',
        fields: [
          field('resume', 'Resume', { file: true }),
          field('portfolio', 'Portfolio'),
          field('audioIntro', 'Audio intro'),
          field('videoIntro', 'Video intro'),
          field('notes', 'Notes', { wide: true }),
        ],
      },
    ],
    consent: [
      field('consentCall', 'Phone calls', { consent: true }),
      field('consentSms', 'SMS', { consent: true }),
      field('consentTerms', 'Privacy & terms', { consent: true }),
    ],
    table: [
      { type: 'person', label: 'Candidate', nameKey: 'fullName', emailKey: 'email' },
      { type: 'text', label: 'Opening', keys: ['jobTitle'] },
      { type: 'text', label: 'Country', keys: ['country'] },
      { type: 'text', label: 'City', keys: ['city'] },
      { type: 'text', label: 'Desired role', keys: ['role'] },
      { type: 'text', label: 'Languages', keys: ['languages'] },
      { type: 'text', label: 'Experience', keys: ['experience'] },
      { type: 'text', label: 'Phone', keys: ['phone'] },
    ],
  },
  contact: {
    profileTitle: 'Contact',
    profileHint: 'Fields from the Contact form.',
    profile: [
      field('fullName', 'Full name', { row: 'full_name' }),
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('company', 'Company / organization', { row: 'company' }),
    ],
    copy: [
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
    ],
    sections: [
      {
        title: 'Inquiry',
        fields: [
          field('inquiryType', 'Inquiry type', { keys: ['inquiryType', 'inquiry'] }),
          field('subject', 'Subject'),
          field('preferredContact', 'Preferred contact', { keys: ['preferredContact', 'method'] }),
          field('message', 'Message', { wide: true }),
        ],
      },
    ],
    consent: [
      field('consentCall', 'Phone calls', { consent: true }),
      field('consentSms', 'SMS', { consent: true }),
      field('consentTerms', 'Privacy & terms', { consent: true }),
    ],
    table: [
      { type: 'person', label: 'Person', nameKey: 'fullName', emailKey: 'email' },
      { type: 'text', label: 'Company', keys: ['company'] },
      { type: 'text', label: 'Inquiry type', keys: ['inquiryType', 'inquiry'] },
      { type: 'text', label: 'Subject', keys: ['subject'] },
      { type: 'text', label: 'Preferred contact', keys: ['preferredContact', 'method'] },
      { type: 'text', label: 'Phone', keys: ['phone'] },
    ],
  },
  partner: {
    profileTitle: 'Partner',
    profileHint: 'Fields from the Partner form.',
    profile: [
      field('organization', 'Organization', { row: 'company' }),
      field('fullName', 'Full name', { row: 'full_name' }),
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('partnerType', 'Partner type'),
      field('country', 'Country'),
      field('website', 'Website'),
    ],
    copy: [
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('website', 'Website'),
    ],
    sections: [
      {
        title: 'Partnership details',
        fields: [
          field('candidatesPerMonth', 'Candidates / month'),
          field('focusArea', 'Focus area'),
          field('english', 'English'),
          field('goals', 'Goals', { wide: true }),
        ],
      },
    ],
    consent: [
      field('consentCall', 'Phone calls', { consent: true }),
      field('consentSms', 'SMS', { consent: true }),
      field('consentTerms', 'Privacy & terms', { consent: true }),
    ],
    table: [
      { type: 'person', label: 'Contact', nameKey: 'fullName', emailKey: 'email' },
      { type: 'text', label: 'Organization', keys: ['organization', 'company'] },
      { type: 'text', label: 'Partner type', keys: ['partnerType', 'type'] },
      { type: 'text', label: 'Country', keys: ['country', 'region'] },
      { type: 'text', label: 'Focus area', keys: ['focusArea'] },
      { type: 'text', label: 'Phone', keys: ['phone'] },
    ],
  },
  dispatch: {
    profileTitle: 'Carrier',
    profileHint: 'Fields from the Dispatch form.',
    profile: [
      field('company', 'Carrier name', { row: 'company' }),
      field('fullName', 'Full name', { row: 'full_name' }),
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('mcDot', 'MC / DOT'),
      field('location', 'Location'),
    ],
    copy: [
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('mcDot', 'MC / DOT'),
    ],
    sections: [
      {
        title: 'Fleet & lanes',
        fields: [
          field('fleetType', 'Fleet type'),
          field('truckCount', 'Truck count'),
          field('equipment', 'Equipment'),
          field('lanes', 'Lanes', { wide: true }),
          field('avoidStates', 'Avoid states'),
          field('deadhead', 'Deadhead'),
          field('rpm', 'RPM'),
          field('services', 'Services'),
        ],
      },
      {
        title: 'Additional details',
        fields: [
          field('hasDispatcher', 'Current dispatcher'),
          field('timeline', 'Start timeline'),
          field('factoring', 'Factoring company'),
          field('notes', 'Notes', { wide: true }),
        ],
      },
    ],
    consent: [
      field('consentCall', 'Phone calls', { consent: true }),
      field('consentSms', 'SMS', { consent: true }),
      field('consentTerms', 'Privacy & terms', { consent: true }),
    ],
    table: [
      { type: 'person', label: 'Contact', nameKey: 'fullName', emailKey: 'email' },
      { type: 'text', label: 'Carrier', keys: ['company'] },
      { type: 'text', label: 'Location', keys: ['location'] },
      { type: 'text', label: 'Equipment', keys: ['equipment'] },
      { type: 'text', label: 'Trucks', keys: ['truckCount'] },
      { type: 'text', label: 'Lanes', keys: ['lanes'] },
      { type: 'text', label: 'Phone', keys: ['phone'] },
    ],
  },
  home_service: {
    profileTitle: 'Business',
    profileHint: 'Fields from the Home Service form.',
    profile: [
      field('company', 'Business name', { row: 'company' }),
      field('fullName', 'Full name', { row: 'full_name' }),
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('website', 'Website'),
      field('serviceArea', 'Service area'),
    ],
    copy: [
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
    ],
    sections: [
      {
        title: 'Operations',
        fields: [
          field('serviceTypes', 'Service types'),
          field('category', 'Category'),
          field('technicians', 'Technicians'),
          field('officeSize', 'Office size'),
          field('supportTypes', 'Support types'),
          field('teamType', 'Team type'),
          field('afterHours', 'After hours'),
          field('intake', 'Intake'),
          field('coverage', 'Coverage'),
          field('crm', 'CRM'),
          field('phones', 'Phone systems'),
          field('notes', 'Notes', { wide: true }),
        ],
      },
    ],
    consent: [
      field('consentCall', 'Phone calls', { consent: true }),
      field('consentSms', 'SMS', { consent: true }),
      field('consentTerms', 'Privacy & terms', { consent: true }),
    ],
    table: [
      { type: 'person', label: 'Contact', nameKey: 'fullName', emailKey: 'email' },
      { type: 'text', label: 'Business', keys: ['company'] },
      { type: 'text', label: 'Service area', keys: ['serviceArea'] },
      { type: 'text', label: 'Category', keys: ['category'] },
      { type: 'text', label: 'Technicians', keys: ['technicians'] },
      { type: 'text', label: 'Coverage', keys: ['coverage'] },
      { type: 'text', label: 'Phone', keys: ['phone'] },
    ],
  },
  book_call: {
    profileTitle: 'Consultation',
    profileHint: 'Fields from the Book a Call form.',
    profile: [
      field('name', 'Full name', { row: 'full_name' }),
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
      field('company', 'Company name', { row: 'company' }),
      field('jobTitle', 'Job title'),
    ],
    copy: [
      field('email', 'Work email', { row: 'email' }),
      field('phone', 'Phone number'),
    ],
    sections: [
      {
        title: 'Call details',
        fields: [
          field('teamSize', 'Team size', { keys: ['teamSize', 'length'] }),
          field('timeZone', 'Time zone'),
          field('discussion', 'What they want to discuss', { wide: true, keys: ['discussion', 'topic'] }),
        ],
      },
    ],
    consent: [
      field('consentCall', 'Phone calls', { consent: true }),
      field('consentSms', 'SMS', { consent: true }),
      field('consentTerms', 'Privacy & terms', { consent: true }),
    ],
    table: [
      { type: 'person', label: 'Name', nameKey: 'name', emailKey: 'email' },
      { type: 'text', label: 'Company', keys: ['company'] },
      { type: 'text', label: 'Job title', keys: ['jobTitle'] },
      { type: 'text', label: 'Team size', keys: ['teamSize'] },
      { type: 'text', label: 'Time zone', keys: ['timeZone'] },
      { type: 'text', label: 'Phone', keys: ['phone'] },
    ],
  },
  newsletter: {
    profileTitle: 'Subscriber',
    profileHint: 'Fields from the newsletter form.',
    profile: [
      field('email', 'Email', { row: 'email' }),
    ],
    copy: [
      field('email', 'Email', { row: 'email' }),
    ],
    sections: [],
    consent: [],
    table: [
      { type: 'person', label: 'Subscriber', nameKey: 'email', emailKey: 'email' },
    ],
  },
}

export function formSchema(type) {
  return FORM_SCHEMAS[type] || FORM_SCHEMAS.contact
}

export function resolveField(row, spec) {
  const payload = row?.payload || {}
  const keys = [spec.key, ...(spec.keys || [])].filter(Boolean)
  if (spec.consent) return consentYes(payload, spec.key) ? 'Yes' : 'No'
  if (spec.row && row?.[spec.row]) return displayValue(row[spec.row])
  for (const key of keys) {
    if (['full_name', 'fullName', 'name', 'contactPerson'].includes(key) && row?.full_name) {
      return displayValue(row.full_name)
    }
    if (['email', 'workEmail'].includes(key) && row?.email) return displayValue(row.email)
    if (['company', 'companyName', 'organization'].includes(key) && row?.company) {
      return displayValue(row.company)
    }
    const fromPayload = payloadGet(payload, [key])
    if (fromPayload) return displayValue(fromPayload)
  }
  return '—'
}
