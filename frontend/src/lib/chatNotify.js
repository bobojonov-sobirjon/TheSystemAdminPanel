export function playChatBeep() {
  try {
    const ctx = new AudioContext()
    const osc = ctx.createOscillator()
    const gain = ctx.createGain()
    osc.type = 'sine'
    osc.frequency.value = 740
    gain.gain.value = 0.05
    osc.connect(gain)
    gain.connect(ctx.destination)
    osc.start()
    osc.stop(ctx.currentTime + 0.16)
  } catch {
    /* ignore */
  }
}

export const CHAT_READ_KEY = 'the-system-chat-read'

export function loadChatReads() {
  try {
    return JSON.parse(localStorage.getItem(CHAT_READ_KEY) || '{}')
  } catch {
    return {}
  }
}

export function roomStamp(item) {
  if (!item) return ''
  return String(item.last_message_id || item.last_message || '')
}

export function calcRoomUnread(item, reads, viewingId) {
  if (!item) return 0
  if (Number(viewingId) === Number(item.id)) return 0
  const stamp = roomStamp(item)
  if (stamp && (reads[item.id] === stamp || reads[String(item.id)] === stamp)) return 0
  if (item.last_sender === 'visitor') {
    const fromApi = Number(item.unread_count)
    return fromApi > 0 ? fromApi : 1
  }
  return 0
}

export function adminChatWsUrl(token) {
  const proto = window.location.protocol === 'https:' ? 'wss' : 'ws'
  return `${proto}://${window.location.host}/api/chat/ws?token=${encodeURIComponent(token)}`
}
