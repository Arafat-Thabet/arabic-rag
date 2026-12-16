import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AuthProvider, useAuth } from './auth/AuthContext'
import { AppShell } from './components/AppShell'
import { LoginPage } from './components/LoginPage'
import { AskPage } from './components/AskPage'
import { DocumentsPage } from './components/DocumentsPage'
import { UsersPage } from './components/UsersPage'

function PrivateApp() {
  const { user, isLoading } = useAuth()

  if (isLoading) return <div className="flex min-h-screen items-center justify-center font-sans"><p className="text-zinc-500">جاري استعادة الجلسة…</p></div>
  if (!user) return <LoginPage />

  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<AskPage />} />
        <Route path="/documents" element={<DocumentsPage />} />
        <Route path="/users" element={<UsersPage />} />
      </Routes>
    </AppShell>
  )
}

export function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <PrivateApp />
      </AuthProvider>
    </BrowserRouter>
  )
}
