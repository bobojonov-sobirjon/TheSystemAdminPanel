import { createContext, useContext, useEffect, useMemo, useRef, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { api, getToken } from '../api/client'
import {
  adminChatWsUrl,
  calcRoomUnread,
  CHAT_READ_KEY,
  loadChatReads,
  playChatBeep,
  roomStamp,
} from '../lib/chatNotify'

const ChatNotifyContext = createContext(null)
const TITLE = 'THE SYSTEM Admin'

export function ChatNotifyProvider({ children }) {
  const { pathname } = useLocation()
  const [items, setItems] = useState([])
  const [reads, setReads] = useState(loadChatReads)
  const [viewingId, setViewingId] = useState(null)
  const [toast, setToast] = useState('')
  const readyRef = useRef(false)
  const prevStampRef = useRef({})
  const onChat = pathname.startsWith('/chat')

  const waiting = useMemo(
    () => items.reduce((sum, item) => sum + calcRoomUnread(item, reads, viewingId), 0),
    [items, reads, viewingId],
  )

  const markRead = (id, stamp) => {
    if (!id || stamp == null || stamp === '') return
    const key = String(stamp)
    setReads((prev) => {
      const next = { ...prev, [id]: key, [String(id)]: key }
      localStorage.setItem(CHAT_READ_KEY, JSON.stringify(next))
      return next
    })
    const numeric = Number(stamp)
    if (Number.isFinite(numeric) && numeric > 0) {
      api(`/api/chat/conversations/${id}/read`, { method: 'POST', body: { last_message_id: numeric } }).catch(() => {})
    }
  }

  const ingest = (list) => {
    const nextItems = list.items || []
    setItems(nextItems)
    let preview = ''
    let fresh = 0
    for (const item of nextItems) {
      const stamp = roomStamp(item)
      const prev = prevStampRef.current[item.id]
      if (readyRef.current && item.last_sender === 'visitor' && stamp && stamp !== prev) {
        if (Number(viewingId) !== Number(item.id)) {
          fresh += 1
          preview = item.last_message || 'New visitor message'
        }
      }
      if (stamp) prevStampRef.current[item.id] = stamp
    }
    readyRef.current = true
    if (fresh && !onChat) {
      playChatBeep()
      setToast(preview)
      window.setTimeout(() => setToast(''), 4000)
    }
  }

  useEffect(() => {
    let cancelled = false
    const load = async () => {
      try {
        const list = await api('/api/chat/conversations')
        if (!cancelled) ingest(list)
      } catch {
        /* ignore */
      }
    }
    load()
    const poll = window.setInterval(load, 4000)
    return () => {
      cancelled = true
      window.clearInterval(poll)
    }
  }, [onChat, viewingId])

  useEffect(() => {
    const token = getToken()
    if (!token) return undefined
    let socket
    try {
      socket = new WebSocket(adminChatWsUrl(token))
    } catch {
      return undefined
    }
    socket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data)
        if (payload.type !== 'message' || payload.sender !== 'visitor') return
        api('/api/chat/conversations').then(ingest).catch(() => {})
      } catch {
        /* ignore */
      }
    }
    return () => socket.close()
  }, [onChat, viewingId])

  useEffect(() => {
    if (!waiting || onChat) {
      document.title = TITLE
      return undefined
    }
    let on = true
    const timer = window.setInterval(() => {
      document.title = on ? `(${waiting}) New chat message` : TITLE
      on = !on
    }, 1100)
    return () => {
      window.clearInterval(timer)
      document.title = TITLE
    }
  }, [waiting, onChat])

  const value = useMemo(
    () => ({ waiting, toast, reads, items, viewingId, setViewingId, markRead }),
    [waiting, toast, reads, items, viewingId],
  )
  return <ChatNotifyContext.Provider value={value}>{children}</ChatNotifyContext.Provider>
}

export function useChatNotify() {
  return useContext(ChatNotifyContext) || {
    waiting: 0,
    toast: '',
    reads: {},
    items: [],
    viewingId: null,
    setViewingId: () => {},
    markRead: () => {},
  }
}
