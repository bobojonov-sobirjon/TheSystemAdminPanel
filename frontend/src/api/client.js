import { beginProgress } from '../lib/progress.js'

const TOKEN_KEY = 'the-system-admin-token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  else localStorage.removeItem(TOKEN_KEY)
}

// `track: true` shows the top progress bar. Use it for user actions, never for polling.
export async function api(path, { track = false, ...options } = {}) {
  if (!track) return request(path, options)
  const done = beginProgress()
  try {
    return await request(path, options)
  } finally {
    done()
  }
}

async function request(path, { method = 'GET', body, headers, formData = false } = {}) {
  const token = getToken()
  const isForm = formData || (typeof FormData !== 'undefined' && body instanceof FormData)
  const res = await fetch(path, {
    method,
    headers: {
      ...(body && !isForm ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...headers,
    },
    body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
  })

  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const detail = data.detail
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg || JSON.stringify(item)).join(', ')
      : detail || 'Request failed'
    const error = new Error(message)
    error.status = res.status
    error.data = data
    throw error
  }
  return data
}
