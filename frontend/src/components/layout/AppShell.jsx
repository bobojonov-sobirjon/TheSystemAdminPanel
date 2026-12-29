import { useEffect, useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import {
  BarChart3,
  Briefcase,
  CalendarDays,
  ChevronRight,
  FileText,
  Inbox,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageCircle,
  Settings,
  Sparkles,
  X,
} from 'lucide-react'
import Logo from '../Logo.jsx'
import { api } from '../../api/client'
import { FORM_TYPES } from '../../constants/forms'
import { useAuth } from '../../context/AuthContext.jsx'
import { useChatNotify } from '../../context/ChatNotifyContext.jsx'

const NAV_GROUPS = [
  {
    label: 'General',
    items: [{ to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true }],
  },
  {
    label: 'CMS',
    items: [
      { to: '/pages', label: 'Pages', icon: FileText },
      { to: '/jobs', label: 'Jobs', icon: Briefcase },
      { to: '/success-stories', label: 'Success Stories', icon: Sparkles },
    ],
  },
  {
    label: 'Inbox',
    items: [
      {
        key: 'submissions',
        label: 'Submissions',
        icon: Inbox,
        children: FORM_TYPES.map((item) => ({ to: `/forms/${item.id}`, label: item.label, type: item.id })),
      },
      { to: '/chat', label: 'Live chat', icon: MessageCircle },
    ],
  },
  {
    label: 'Workspace',
    items: [
      { to: '/calendar', label: 'Calendar', icon: CalendarDays },
      { to: '/reports', label: 'Reports', icon: BarChart3 },
      { to: '/settings', label: 'Settings', icon: Settings },
    ],
  },
]

function pageTitle(pathname) {
  if (pathname === '/') return 'Dashboard'
  if (pathname.startsWith('/pages')) return 'Pages'
  if (pathname.startsWith('/jobs')) return 'Jobs'
  if (pathname.startsWith('/success-stories')) return 'Success Stories'
  if (pathname.startsWith('/forms')) return 'Submissions'
  if (pathname.startsWith('/chat')) return 'Live chat'
  if (pathname.startsWith('/calendar')) return 'Calendar'
  if (pathname.startsWith('/reports')) return 'Reports'
  if (pathname.startsWith('/settings')) return 'Settings'
  return 'Admin'
}

export default function AppShell({ children }) {
  const { user, logout } = useAuth()
  const { waiting, toast } = useChatNotify()
  const { pathname } = useLocation()
  const [formsNew, setFormsNew] = useState(0)
  const [formGroups, setFormGroups] = useState([])
  const [openSubs, setOpenSubs] = useState(pathname.startsWith('/forms'))
  const [navOpen, setNavOpen] = useState(false)
  const isEditor = pathname.startsWith('/pages/') && pathname !== '/pages'
  const newByType = Object.fromEntries(formGroups.map((group) => [group.id, Number(group.new) || 0]))
  const unreadForms = Number(formsNew) || 0

  useEffect(() => {
    setNavOpen(false)
  }, [pathname])

  useEffect(() => {
    if (pathname.startsWith('/forms')) setOpenSubs(true)
  }, [pathname])

  useEffect(() => {
    if (!navOpen) return undefined
    const prev = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      document.body.style.overflow = prev
    }
  }, [navOpen])

  useEffect(() => {
    let cancelled = false
    const load = () => {
      api('/api/forms/counts')
        .then((data) => {
          if (cancelled) return
          setFormsNew(Number(data.new) || 0)
          setFormGroups(data.groups || [])
        })
        .catch(() => {})
    }
    load()
    const timer = window.setInterval(load, 5000)
    const onFormsChange = () => load()
    const onFocus = () => load()
    window.addEventListener('the-system-forms-change', onFormsChange)
    window.addEventListener('focus', onFocus)
    document.addEventListener('visibilitychange', onFocus)
    return () => {
      cancelled = true
      window.clearInterval(timer)
      window.removeEventListener('the-system-forms-change', onFormsChange)
      window.removeEventListener('focus', onFocus)
      document.removeEventListener('visibilitychange', onFocus)
    }
  }, [pathname])

  const toggleSubs = () => {
    setOpenSubs((value) => {
      const next = !value
      if (next) {
        api('/api/forms/counts')
          .then((data) => {
            setFormsNew(Number(data.new) || 0)
            setFormGroups(data.groups || [])
          })
          .catch(() => {})
      }
      return next
    })
  }

  const nav = (
    <>
      <div className="app-sidebar__brand">
        <Logo light />
        <p>Admin workspace</p>
      </div>

      <nav className="app-sidebar__nav">
        {NAV_GROUPS.map((group) => (
          <div key={group.label} className="app-sidebar__group">
            <p className="app-sidebar__label">{group.label}</p>
            {group.items.map((item) =>
              item.children ? (
                <div key={item.key}>
                  <button
                    type="button"
                    className={`sidebar-link is-parent ${openSubs || pathname.startsWith('/forms') ? 'is-open' : ''}`}
                    onClick={toggleSubs}
                  >
                    <item.icon className="sidebar-link__icon" strokeWidth={1.75} />
                    <span className="sidebar-link__text">{item.label}</span>
                    {unreadForms > 0 ? <span className="sidebar-link__badge">{unreadForms}</span> : null}
                    <ChevronRight
                      className={`sidebar-link__chevron ${openSubs ? 'is-open' : ''}`}
                      strokeWidth={1.75}
                    />
                  </button>
                  {openSubs && (
                    <div className="sidebar-sub">
                      {item.children.map((child) => (
                        <NavLink
                          key={child.to}
                          to={child.to}
                          className={() =>
                            `sidebar-link is-child ${pathname === child.to || pathname.startsWith(`${child.to}/`) ? 'is-active' : ''}`
                          }
                        >
                          <span className="sidebar-link__text">{child.label}</span>
                          {newByType[child.type] > 0 ? (
                            <span className="sidebar-link__badge">{newByType[child.type]}</span>
                          ) : null}
                        </NavLink>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  className={({ isActive }) => `sidebar-link ${isActive ? 'is-active' : ''}`}
                >
                  <item.icon className="sidebar-link__icon" strokeWidth={1.75} />
                  <span className="sidebar-link__text">{item.label}</span>
                  {item.to === '/chat' && waiting > 0 && (
                    <span className="sidebar-link__badge">{waiting}</span>
                  )}
                  <ChevronRight className="sidebar-link__chevron" strokeWidth={1.75} />
                </NavLink>
              ),
            )}
          </div>
        ))}
      </nav>

      <div className="app-sidebar__foot">
        <div className="app-sidebar__user">
          <div className="app-sidebar__avatar">{(user?.full_name || 'A').slice(0, 1)}</div>
          <div className="min-w-0 flex-1">
            <p className="truncate text-[13px] font-semibold">{user?.full_name}</p>
            <p className="truncate text-[11px] text-white/40">{user?.email}</p>
          </div>
        </div>
        <button type="button" className="app-sidebar__logout" onClick={logout}>
          <LogOut className="h-3.5 w-3.5" />
          Sign out
        </button>
      </div>
    </>
  )

  return (
    <div className={`app-shell ${navOpen ? 'is-nav-open' : ''}`}>
      <header className="app-topbar">
        <button
          type="button"
          className="app-topbar__menu"
          aria-label={navOpen ? 'Close menu' : 'Open menu'}
          aria-expanded={navOpen}
          onClick={() => setNavOpen((v) => !v)}
        >
          {navOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
        <div className="app-topbar__title">
          <Logo className="app-topbar__logo" />
          <span>{pageTitle(pathname)}</span>
        </div>
        {waiting > 0 ? <span className="app-topbar__badge">{waiting}</span> : <span className="app-topbar__spacer" />}
      </header>

      <button
        type="button"
        className="app-nav-backdrop"
        aria-label="Close menu"
        tabIndex={navOpen ? 0 : -1}
        onClick={() => setNavOpen(false)}
      />

      <aside className="app-sidebar">{nav}</aside>

      <div className={`app-main ${isEditor ? 'is-editor' : ''}`}>{children}</div>
      {toast ? <div className="chat-toast">{toast}</div> : null}
    </div>
  )
}
