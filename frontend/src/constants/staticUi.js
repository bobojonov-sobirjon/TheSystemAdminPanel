const BUTTONS_RU = {
  'Hire Remote Talent': 'Нанять удалённых специалистов',
  Hire: 'Нанять',
  'Find Remote Jobs': 'Найти удалённую работу',
  'Start Hiring Talent': 'Начать найм',
  'Apply as a Candidate': 'Откликнуться как кандидат',
  'Start Hiring': 'Начать найм',
  'Start a hiring request': 'Оставить заявку на найм',
  'Apply for Remote Jobs': 'Откликнуться на вакансии',
  Apply: 'Откликнуться',
  'Apply now': 'Откликнуться',
  'Start your application': 'Начать заявку',
  'Contact support': 'Связаться с поддержкой',
  'Request support': 'Запросить поддержку',
  'Book a call': 'Записаться на звонок',
  'Request managed dispatch': 'Запросить диспетчеризацию',
  'Request dispatch': 'Запросить диспетчеризацию',
  'Become a partner': 'Стать партнёром',
  'Become a Partner': 'Стать партнёром',
  'Talk to the team': 'Связаться с командой',
  'Apply as a candidate': 'Откликнуться как кандидат',
  'Hire talent': 'Нанять специалистов',
  'Explore Our Mission': 'Наша миссия',
  'Hire from Uzbekistan': 'Нанять из Узбекистана',
  'Start hiring': 'Начать найм',
  'Contact us': 'Связаться с нами',
  'Send a message': 'Отправить сообщение',
  'Contact the team': 'Связаться с командой',
  Subscribe: 'Подписаться',
  'Enter your email': 'Введите email',
  Language: 'Язык',
  'Learn more →': 'Подробнее →',
  'View all FAQs': 'Все вопросы',
  'Explore hiring process': 'Как проходит найм',
  'See candidate journey': 'Путь кандидата',
}

export const FORM_UI = {
  en: {
    hire_title: 'Hire Remote Talent',
    hire_subtitle: 'Hiring Request Form',
    hire_description: "Tell us about your hiring needs and we'll find the perfect talent for you.",
    apply_title: 'Apply for Remote Jobs',
    apply_subtitle: 'Candidate Application Form',
    contact_title: 'Send Us a Message',
    contact_subtitle: "We'd love to hear from you.",
    partner_title: 'Become a Partner',
    dispatch_title: 'Request Managed Dispatch',
    home_service_title: 'Build Your Home Service Support Team',
    full_name: 'Full Name',
    email: 'Work Email',
    phone: 'Phone Number',
    company: 'Company',
    submit: 'Send Message',
    sending: 'Submitting...',
    secure: 'Your information is secure and confidential.',
    placeholder_name: 'Enter your full name',
    placeholder_email: 'name@company.com',
    placeholder_email_simple: 'Enter your email',
    close: 'Close',
    select: 'Select an option',
  },
  ru: {
    hire_title: 'Нанять удалённых специалистов',
    hire_subtitle: 'Заявка на найм',
    hire_description: 'Расскажите о вакансии — мы подберём подходящих специалистов.',
    apply_title: 'Откликнуться на вакансии',
    apply_subtitle: 'Анкета кандидата',
    contact_title: 'Написать нам',
    contact_subtitle: 'Мы будем рады вашему сообщению.',
    partner_title: 'Стать партнёром',
    dispatch_title: 'Запросить диспетчеризацию',
    home_service_title: 'Собрать команду для home service',
    full_name: 'Полное имя',
    email: 'Рабочий email',
    phone: 'Телефон',
    company: 'Компания',
    submit: 'Отправить',
    sending: 'Отправка...',
    secure: 'Ваши данные защищены и конфиденциальны.',
    placeholder_name: 'Введите полное имя',
    placeholder_email: 'name@company.com',
    placeholder_email_simple: 'Введите email',
    close: 'Закрыть',
    select: 'Выберите вариант',
  },
}

const STATIC_KEYS = new Set([
  'email_placeholder',
  'full_name',
  'email',
  'submit',
])

const STATIC_PAGES = new Set(['forms-ui'])

export function isStaticPage(slug) {
  return STATIC_PAGES.has(slug)
}

export function isStaticField(field, section, pageSlug) {
  if (!field) return false
  if (pageSlug && STATIC_PAGES.has(pageSlug)) return true
  if (section?.kind === 'form') return true
  const key = field.field_key || ''
  if (STATIC_KEYS.has(key)) return true
  return /(_placeholder)$/.test(key)
}

export function staticButton(locale, english) {
  const source = (english || '').trim()
  if (!source) return ''
  if (locale === 'ru') return BUTTONS_RU[source] || source
  return source
}

export function formUi(locale, key) {
  const pack = FORM_UI[locale] || FORM_UI.en
  return pack[key] || FORM_UI.en[key] || key
}
