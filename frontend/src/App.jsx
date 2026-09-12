import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './context/AuthContext.jsx'
import { ChatNotifyProvider } from './context/ChatNotifyContext.jsx'
import AppShell from './components/layout/AppShell.jsx'
import DesktopOnlyNotice from './components/DesktopOnlyNotice.jsx'
import { useIsDesktop } from './hooks/useMediaQuery.js'
import LoginPage from './pages/LoginPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import PagesListPage from './pages/PagesListPage.jsx'
import PageEditorPage from './pages/PageEditorPage.jsx'
import FormsPage from './pages/FormsPage.jsx'
import FormDetailPage from './pages/FormDetailPage.jsx'
import ChatPage from './pages/ChatPage.jsx'
import CalendarPage from './pages/CalendarPage.jsx'
import ReportsPage from './pages/ReportsPage.jsx'
import SettingsPage from './pages/SettingsPage.jsx'
import JobsPage from './pages/JobsPage.jsx'
import JobEditPage from './pages/JobEditPage.jsx'
import SuccessStoriesAdminPage from './pages/SuccessStoriesAdminPage.jsx'
import SuccessStoryEditPage from './pages/SuccessStoryEditPage.jsx'

function Guard({ children }) {
  const { user, loading } = useAuth()
  if (loading) {
    return (
      <div className="min-h-screen grid place-items-center bg-[#f4f7fb] text-slate-500 text-sm">
        Loading workspace…
      </div>
    )
  }
  if (!user) return <Navigate to="/login" replace />
  return children
}

function PagesDesktopGate({ children }) {
  const isDesktop = useIsDesktop()
  if (!isDesktop) return <DesktopOnlyNotice />
  return children
}

export default function App() {
  const { user } = useAuth()

  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/" replace /> : <LoginPage />} />
      <Route
        path="/*"
        element={
          <Guard>
            <ChatNotifyProvider>
            <AppShell>
              <Routes>
                <Route path="/" element={<DashboardPage />} />
                <Route
                  path="/pages"
                  element={(
                    <PagesDesktopGate>
                      <PagesListPage />
                    </PagesDesktopGate>
                  )}
                />
                <Route
                  path="/pages/:id"
                  element={(
                    <PagesDesktopGate>
                      <PageEditorPage />
                    </PagesDesktopGate>
                  )}
                />
                <Route path="/forms" element={<Navigate to="/forms/hire" replace />} />
                <Route path="/forms/:type" element={<FormsPage />} />
                <Route path="/forms/:type/:id" element={<FormDetailPage />} />
                <Route path="/jobs" element={<JobsPage />} />
                <Route path="/jobs/:id" element={<JobEditPage />} />
                <Route path="/success-stories" element={<SuccessStoriesAdminPage />} />
                <Route path="/success-stories/:id" element={<SuccessStoryEditPage />} />
                <Route path="/calendar" element={<CalendarPage />} />
                <Route path="/chat" element={<ChatPage />} />
                <Route path="/reports" element={<ReportsPage />} />
                <Route path="/settings" element={<SettingsPage />} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </AppShell>
            </ChatNotifyProvider>
          </Guard>
        }
      />
    </Routes>
  )
}
