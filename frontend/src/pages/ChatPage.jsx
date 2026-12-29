import { useEffect, useRef, useState } from 'react'
import { Building2, Send, Smile } from 'lucide-react'
import { api } from '../api/client'
import { ChatSkeleton, Spinner } from '../components/loaders/Loaders.jsx'
import { useChatNotify } from '../context/ChatNotifyContext.jsx'
import { calcRoomUnread, roomStamp } from '../lib/chatNotify'

function isOnline(lastSeen) {
  if (!lastSeen) return false
  const t = Date.parse(lastSeen)
  if (Number.isNaN(t)) return false
  return Date.now() - t < 2 * 60 * 1000
}

function guestLabel(item) {
  if (item.visitor_name && item.visitor_name !== 'Visitor') return item.visitor_name
  const token = item.visitor_token || ''
  return token ? `Guest ${token.slice(-4).toUpperCase()}` : 'Guest'
}

export default function ChatPage() {
  const { reads, viewingId, setViewingId, markRead, waiting } = useChatNotify()
  const [data, setData] = useState(null)
  const [active, setActive] = useState(null)
  const [status, setStatus] = useState('')
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const threadRef = useRef(null)
  const activeId = useRef(null)

  const loadList = async (track = false) => {
    const list = await api(`/api/chat/conversations${status ? `?status=${status}` : ''}`, { track })
    setData(list)
    let keepId = activeId.current
    if (!keepId || !list.items.some((item) => item.id === keepId)) {
      keepId = list.items[0]?.id || null
    }
    if (!keepId) {
      setActive(null)
      activeId.current = null
      return
    }
    try {
      const conv = await api(`/api/chat/conversations/${keepId}`)
      setActive(conv)
      activeId.current = conv.id
      setViewingId(conv.id)
      const row = list.items.find((item) => item.id === conv.id)
      const lastId = conv.messages?.[conv.messages.length - 1]?.id
      markRead(conv.id, lastId || roomStamp(row) || conv.messages?.[conv.messages.length - 1]?.body)
    } catch {
      setActive(null)
      activeId.current = null
    }
  }

  useEffect(() => {
    loadList(Boolean(data))
    const timer = setInterval(() => loadList(), 4000)
    return () => {
      clearInterval(timer)
      setViewingId(null)
    }
  }, [status])

  useEffect(() => {
    if (threadRef.current) threadRef.current.scrollTop = threadRef.current.scrollHeight
  }, [active?.messages?.length])

  const open = async (id) => {
    const row = data?.items.find((item) => item.id === id)
    if (row) markRead(id, roomStamp(row))
    activeId.current = id
    setViewingId(id)
    const conv = await api(`/api/chat/conversations/${id}`, { track: true })
    setActive(conv)
    const lastId = conv.messages?.[conv.messages.length - 1]?.id
    markRead(id, lastId || roomStamp(row) || conv.messages?.[conv.messages.length - 1]?.body)
  }

  const send = async (e) => {
    e.preventDefault()
    if (!text.trim() || !active || sending) return
    setSending(true)
    try {
      await api(`/api/chat/conversations/${active.id}/messages`, { method: 'POST', body: { body: text.trim() } })
      setText('')
      await loadList()
    } finally {
      setSending(false)
    }
  }

  const setConvStatus = async (next) => {
    await api(`/api/chat/conversations/${active.id}`, { method: 'PATCH', body: { status: next }, track: true })
    await loadList()
  }

  const online = isOnline(active?.last_seen)
  const listUnread = waiting

  return (
    <div className="h-full max-w-6xl mx-auto flex flex-col min-h-0">
      <div className="shrink-0 mb-4">
        <p className="text-[11px] font-bold tracking-[0.18em] text-primary uppercase">Inbox</p>
        <h1 className="mt-1 font-serif text-2xl sm:text-3xl text-navy">Live chat</h1>
        <p className="mt-2 text-sm text-slate-500 max-w-2xl">
          Same browser = same room. Bot asks the first questions, then the visitor writes to you. Your replies go to the site instantly — no FAQ buttons after you join.
        </p>
      </div>

      {!data ? <ChatSkeleton /> : (
      <div className="flex-1 min-h-0 grid lg:grid-cols-[300px_1fr] gap-4">
        <aside className={`stat-card !p-0 overflow-hidden flex flex-col min-h-[280px] lg:min-h-[520px] ${active ? 'hidden lg:flex' : ''}`}>
          <div className="p-3 border-b border-[#eef2f8] flex gap-1">
            {['', 'open', 'pending', 'closed'].map((s) => (
              <button
                key={s || 'all'}
                type="button"
                onClick={() => setStatus(s)}
                className={`relative flex-1 h-8 rounded-lg text-[11px] font-semibold ${status === s ? 'bg-primary text-white' : 'text-slate-500 hover:bg-slate-50'}`}
              >
                {s || 'all'}
                {s === '' && listUnread > 0 && (
                  <span className="chat-unread chat-unread--tab">{listUnread}</span>
                )}
              </button>
            ))}
          </div>
          <div className="flex-1 overflow-auto">
            {data.items.length === 0 ? (
              <div className="px-5 py-10 text-center text-sm text-slate-400">
                No conversations yet. When a visitor writes from the site widget, the thread appears here.
              </div>
            ) : (
              data.items.map((item) => {
                const unread = calcRoomUnread(item, reads, viewingId)
                return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => open(item.id)}
                  className={`w-full text-left px-4 py-3 border-b border-[#f1f5f9] ${active?.id === item.id ? 'bg-primary-light' : 'hover:bg-slate-50'}`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="flex items-center gap-2 min-w-0">
                      <p className={`text-sm truncate ${unread > 0 ? 'font-bold text-navy' : 'font-semibold text-navy'}`}>
                        {guestLabel(item)}
                      </p>
                      {unread > 0 && <span className="chat-unread shrink-0">{unread}</span>}
                    </span>
                    <span className={`badge badge-${item.status}`}>{item.status}</span>
                  </div>
                  <p className="text-xs text-slate-500 mt-1 truncate">{item.last_message}</p>
                  <p className="text-[10px] text-slate-400 mt-1">{item.locale?.toUpperCase() || 'EN'} · {item.page_url || '/'}</p>
                </button>
                )
              })
            )}
          </div>
        </aside>

        <section className={`desk-chat overflow-hidden flex flex-col min-h-[420px] lg:min-h-[520px] ${active ? '' : 'hidden lg:flex'}`}>
          {active ? (
            <>
              <header className="desk-chat__header">
                <div className="desk-chat__brand">
                  <button
                    type="button"
                    className="lg:hidden mr-1 text-sm font-semibold text-primary"
                    onClick={() => {
                      setActive(null)
                      activeId.current = null
                      setViewingId(null)
                    }}
                  >
                    ← Back
                  </button>
                  <span className="desk-chat__avatar">
                    <Building2 strokeWidth={1.8} />
                  </span>
                  <div>
                    <strong>{guestLabel(active)}</strong>
                    <small>
                      {active.visitor_email || 'No email · anonymous guest'}
                      {active.topic ? ` · ${active.topic}` : ''}
                    </small>
                  </div>
                </div>
                <select className="desk-chat__status-select" value={active.status} onChange={(e) => setConvStatus(e.target.value)}>
                  <option value="open">open</option>
                  <option value="pending">pending</option>
                  <option value="closed">closed</option>
                </select>
              </header>
              <div className="desk-chat__online">
                <i className={online ? 'is-on' : ''} />
                {online ? 'Visitor is online' : 'Visitor is offline'}
                {' · '}
                Typically replies instantly
              </div>
              <div className="desk-chat__body" ref={threadRef}>
                {active.messages.map((msg) => (
                  <div key={msg.id} className={`desk-chat__bubble desk-chat__bubble--${msg.sender}`}>
                    <p>{msg.body}</p>
                    <em>{msg.sender === 'visitor' ? 'Visitor' : msg.sender === 'bot' ? 'Assistant' : 'You'}</em>
                  </div>
                ))}
              </div>
              <form className="desk-chat__footer" onSubmit={send}>
                <div className="desk-chat__input">
                  <input
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    placeholder="Type your message..."
                    aria-label="Reply as THE SYSTEM Support"
                  />
                  <Smile className="desk-chat__smile" strokeWidth={1.7} />
                </div>
                <button type="submit" aria-label="Send" disabled={!text.trim() || sending}>
                  {sending ? <Spinner /> : <Send strokeWidth={2} />}
                </button>
              </form>
            </>
          ) : (
            <div className="grid place-items-center h-full px-8 text-center text-slate-400 text-sm">
              {data.items.length === 0
                ? 'Waiting for a real visitor on the site…'
                : 'Select a conversation'}
            </div>
          )}
        </section>
      </div>
      )}
    </div>
  )
}
