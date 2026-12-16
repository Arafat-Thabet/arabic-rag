import type { ReactNode } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { Button } from './ui/button'
import { Badge } from './ui/badge'

export type Tab = 'ask' | 'documents' | 'users'

type AppShellProps = {
  children: ReactNode
}

const roleNames = { reader: 'قارئ', editor: 'محرر', admin: 'مدير' } as const

const navTabs: { id: Tab; label: string; path: string }[] = [
  { id: 'ask', label: 'اسأل سند', path: '/' },
  { id: 'documents', label: 'المستندات', path: '/documents' },
  { id: 'users', label: 'المستخدمون', path: '/users' },
]

export function AppShell({ children }: AppShellProps) {
  const { user, logout } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()

  if (!user) return null

  const tabs = navTabs.filter((t) => t.id !== 'users' || user.role === 'admin')
  const activeTab = tabs.find((t) => location.pathname === t.path)?.id ?? 'ask'

  const handleTabClick = (tab: typeof tabs[0]) => {
    navigate(tab.path)
  }

  return (
    <div className="min-h-screen font-sans" dir="rtl">
      <div className="pointer-events-none fixed inset-0 overflow-hidden" aria-hidden="true">
        <div className="absolute -left-24 top-0 h-72 w-72 rounded-full bg-emerald-200/40 blur-3xl" />
        <div className="absolute -right-16 bottom-0 h-80 w-80 rounded-full bg-teal-200/35 blur-3xl" />
      </div>
      <div className="relative mx-auto max-w-3xl px-4 pb-12 pt-6 sm:px-6">
        <header className="mb-5 rounded-2xl border border-white/60 bg-white/80 p-5 shadow-card backdrop-blur-sm sm:p-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-4">
              <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-600 to-teal-600 text-lg font-bold text-white shadow-md" aria-hidden="true">س</div>
              <div>
                <h1 className="text-2xl font-bold tracking-tight text-zinc-900">سند</h1>
                <p className="mt-1 text-sm text-zinc-600">إجابات عربية من سياسات الشركة، مع المصدر.</p>
              </div>
            </div>
            <div className="flex items-center gap-3 text-xs">
              <div>
                <p className="font-medium text-zinc-700" dir="ltr">{user.email}</p>
                <Badge variant="success" className="mt-1">{roleNames[user.role]}</Badge>
              </div>
              <Button variant="ghost" size="sm" onClick={logout}>خروج</Button>
            </div>
          </div>
          <nav className="mt-5 flex gap-2 border-t border-zinc-100 pt-4" aria-label="التنقل الرئيسي">
            {tabs.map((tab) => (
              <Button
                key={tab.id}
                type="button"
                variant={activeTab === tab.id ? 'default' : 'ghost'}
                size="sm"
                className="flex-1"
                onClick={() => handleTabClick(tab)}
              >
                {tab.label}
              </Button>
            ))}
          </nav>
        </header>
        <main className="rounded-2xl border border-white/70 bg-white/90 p-5 shadow-lift backdrop-blur-sm sm:p-8">{children}</main>
        <footer className="mt-6 text-center text-xs text-zinc-500">Django + pgvector · استرجاع عربي موثوق بالمصادر</footer>
      </div>
    </div>
  )
}
