import { useCallback, useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { createUser, listUsers, updateUser } from '../lib/api'
import type { User } from '../types/api'
import { Button } from './ui/button'
import { Input } from './ui/input'
import { Label } from './ui/label'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from './ui/card'
import { Alert, AlertDescription } from './ui/alert'
import { Badge } from './ui/badge'
import { Select, SelectTrigger, SelectContent, SelectItem, SelectValue } from './ui/select'

const ROLE_OPTIONS = ['reader', 'editor', 'admin'] as const
const ROLE_LABELS: Record<User['role'], string> = { reader: 'قارئ', editor: 'محرر', admin: 'مدير' }

export function UsersPage() {
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [working, setWorking] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const [createEmail, setCreateEmail] = useState('')
  const [createPassword, setCreatePassword] = useState('')
  const [createRole, setCreateRole] = useState<'reader' | 'editor' | 'admin'>('reader')
  const [createActive, setCreateActive] = useState(true)

  const load = useCallback(async () => {
    setError('')
    try {
      const page = await listUsers()
      setUsers(page.results)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'تعذر تحميل المستخدمين.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { void load() }, [load])

  const create = async (event: FormEvent) => {
    event.preventDefault()
    if (!createEmail || !createPassword) return
    setWorking(true)
    setMessage('')
    setError('')
    try {
      await createUser({ email: createEmail.trim(), password: createPassword, role: createRole, is_active: createActive })
      setCreateEmail('')
      setCreatePassword('')
      setCreateRole('reader')
      setCreateActive(true)
      setMessage('تم إنشاء المستخدم بنجاح.')
      await load()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'تعذر إنشاء المستخدم.')
    } finally {
      setWorking(false)
    }
  }

  const toggleActive = async (user: User) => {
    setError('')
    try {
      await updateUser(user.id, { is_active: !user.is_active })
      setUsers((current) => current.map((u) => (u.id === user.id ? { ...u, is_active: !user.is_active } : u)))
      setMessage(`تم ${user.is_active ? 'تعطيل' : 'تفعيل'} المستخدم ${user.email}.`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'تعذر تحديث حالة المستخدم.')
    }
  }

  const changeRole = async (user: User, newRole: User['role']) => {
    if (user.role === newRole) return
    setError('')
    try {
      await updateUser(user.id, { role: newRole })
      setUsers((current) => current.map((u) => (u.id === user.id ? { ...u, role: newRole } : u)))
      setMessage(`تم تغيير دور ${user.email} إلى ${ROLE_LABELS[newRole]}.`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'تعذر تغيير دور المستخدم.')
    }
  }

  const handleCreateRoleChange = (value: string) => {
    if (ROLE_OPTIONS.includes(value as User['role'])) {
      setCreateRole(value as User['role'])
    }
  }

  const handleUserRoleChange = (user: User, value: string) => {
    if (ROLE_OPTIONS.includes(value as User['role'])) {
      changeRole(user, value as User['role'])
    }
  }

  const handleCreateActiveChange = (value: string) => {
    setCreateActive(value === 'true')
  }

  return (
    <section className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>إدارة المستخدمين</CardTitle>
          <CardDescription>المدير فقط. لا توجد صلاحية تسجيل ذاتي.</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={create} className="space-y-4 sm:grid sm:grid-cols-2 sm:gap-4 lg:grid-cols-4">
            <div className="space-y-2 sm:col-span-2 lg:col-span-1">
              <Label htmlFor="create-email" className="text-sm">البريد الإلكتروني</Label>
              <Input
                id="create-email"
                type="email"
                required
                value={createEmail}
                onChange={(e) => setCreateEmail(e.target.value)}
                placeholder="user@company.com"
              />
            </div>
            <div className="space-y-2 sm:col-span-2 lg:col-span-1">
              <Label htmlFor="create-password" className="text-sm">كلمة المرور</Label>
              <Input
                id="create-password"
                type="password"
                required
                value={createPassword}
                onChange={(e) => setCreatePassword(e.target.value)}
                dir="ltr"
                autoComplete="new-password"
              />
            </div>
            <div className="space-y-2 sm:col-span-2 lg:col-span-1">
              <Label htmlFor="create-role" className="text-sm">الدور</Label>
              <Select value={createRole} onValueChange={handleCreateRoleChange}>
                <SelectTrigger id="create-role"><SelectValue placeholder="اختر الدور" /></SelectTrigger>
                <SelectContent>
                  {ROLE_OPTIONS.map((r) => (
                    <SelectItem key={r} value={r}>{ROLE_LABELS[r]}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2 sm:col-span-2 lg:col-span-1">
              <Label htmlFor="create-active" className="text-sm">الحالة</Label>
              <Select value={String(createActive)} onValueChange={handleCreateActiveChange}>
                <SelectTrigger id="create-active"><SelectValue placeholder="اختر الحالة" /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="true">نشط</SelectItem>
                  <SelectItem value="false">معطل</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <Button type="submit" className="sm:col-span-2 lg:col-span-4 justify-self-start" disabled={working}>
              {working ? 'جاري الإنشاء…' : 'إنشاء مستخدم'}
            </Button>
          </form>
        </CardContent>
      </Card>

      {message ? <Alert variant="success"><AlertDescription>{message}</AlertDescription></Alert> : null}
      {error ? <Alert variant="destructive"><AlertDescription>{error}</AlertDescription></Alert> : null}

      <Card>
        <CardContent className="p-0">
          {loading ? (
            <div className="py-8 text-center text-sm text-zinc-500">جاري تحميل المستخدمين…</div>
          ) : users.length === 0 ? (
            <div className="py-12 text-center">
              <p className="text-sm text-zinc-500">لا يوجد مستخدمون.</p>
            </div>
          ) : (
            <ul className="divide-y divide-zinc-100">
              {users.map((user) => (
                <li key={user.id} className="flex flex-wrap items-center justify-between gap-3 py-4 px-6 hover:bg-zinc-50/50">
                  <div className="min-w-0 flex-1">
                    <p className="font-semibold text-zinc-800" dir="ltr">{user.email}</p>
                    <div className="mt-1 flex flex-wrap items-center gap-2">
                      <Badge variant="success" className="text-xs">{ROLE_LABELS[user.role]}</Badge>
                      <Badge variant={user.is_active ? 'default' : 'destructive'} className="text-xs">
                        {user.is_active ? 'نشط' : 'معطل'}
                      </Badge>
                    </div>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => void toggleActive(user)}
                    >
                      {user.is_active ? 'تعطيل' : 'تفعيل'}
                    </Button>
                    <Select value={user.role} onValueChange={(v) => void handleUserRoleChange(user, v)}>
                      <SelectTrigger className="w-auto min-w-[120px]"><SelectValue /></SelectTrigger>
                      <SelectContent>
                        {ROLE_OPTIONS.map((r) => (
                          <SelectItem key={r} value={r}>{ROLE_LABELS[r]}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>
    </section>
  )
}
