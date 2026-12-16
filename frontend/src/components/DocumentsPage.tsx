import { useCallback, useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { useAuth } from '../auth/AuthContext'
import { deleteDocument, listDocuments, reindexDocuments, uploadDocument } from '../lib/api'
import type { DocumentItem } from '../types/api'
import { Button } from './ui/button'
import { Input } from './ui/input'
import { Label } from './ui/label'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from './ui/card'
import { Alert, AlertDescription } from './ui/alert'
import { Badge } from './ui/badge'

export function DocumentsPage() {
  const { user } = useAuth()
  const canEdit = user?.role !== 'reader'
  const [documents, setDocuments] = useState<DocumentItem[]>([])
  const [file, setFile] = useState<File | null>(null)
  const [title, setTitle] = useState('')
  const [loading, setLoading] = useState(true)
  const [working, setWorking] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    setError('')
    try {
      const page = await listDocuments()
      setDocuments(page.results)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'تعذر تحميل المستندات.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { void load() }, [load])

  const upload = async (event: FormEvent) => {
    event.preventDefault()
    if (!file) return
    setWorking(true)
    setMessage('')
    setError('')
    try {
      await uploadDocument(file, title)
      setFile(null)
      setTitle('')
      setMessage('تم رفع المستند وفهرسته بنجاح.')
      await load()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'تعذر رفع المستند.')
    } finally {
      setWorking(false)
    }
  }

  const reindex = async () => {
    setWorking(true)
    setMessage('')
    setError('')
    try {
      const result = await reindexDocuments()
      setMessage(`اكتملت الفهرسة: ${result.indexed} مستندات محدثة، ${result.skipped} دون تغيير، ${result.chunks} مقطعاً.`)
      await load()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'تعذرت إعادة الفهرسة.')
    } finally {
      setWorking(false)
    }
  }

  const remove = async (document: DocumentItem) => {
    if (!window.confirm(`حذف المستند ${document.filename} وكل مقاطعه؟`)) return
    setError('')
    try {
      await deleteDocument(document.id)
      setDocuments((current) => current.filter((item) => item.id !== document.id))
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'تعذر حذف المستند.')
    }
  }

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <CardTitle className="text-xl">مستندات السياسات</CardTitle>
          <CardDescription className="mt-1">الفهرس مشترك بين جميع القراء.</CardDescription>
        </div>
        {canEdit ? (
          <Button variant="secondary" disabled={working} onClick={() => void reindex()}>
            {working ? 'جاري العمل…' : 'إعادة الفهرسة'}
          </Button>
        ) : null}
      </div>

      {canEdit ? (
        <Card className="border-emerald-100 bg-emerald-50/30">
          <CardHeader>
            <CardTitle className="text-base">رفع مستند جديد</CardTitle>
            <CardDescription>ملفات Markdown أو نصية، حد أقصى 5 ميغابايت.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={upload} className="space-y-4 sm:grid sm:grid-cols-2 sm:gap-4">
              <div className="space-y-2 sm:col-span-2">
                <Label htmlFor="document-file" className="text-sm">ملف Markdown أو نصي</Label>
                <Input
                  id="document-file"
                  type="file"
                  required
                  accept=".md,.txt,text/plain,text/markdown"
                  onChange={(event) => setFile(event.target.files?.[0] ?? null)}
                  className="text-sm"
                />
              </div>
              <div className="space-y-2 sm:col-span-2">
                <Label htmlFor="document-title" className="text-sm">عنوان اختياري</Label>
                <Input
                  id="document-title"
                  value={title}
                  onChange={(event) => setTitle(event.target.value)}
                  placeholder="يُستنتج من أول عنوان في الملف"
                />
              </div>
              <Button type="submit" className="sm:col-span-2 sm:justify-self-start" disabled={working || !file}>
                {working ? 'جاري الرفع والفهرسة…' : 'رفع وفهرسة'}
              </Button>
            </form>
          </CardContent>
        </Card>
      ) : null}

      {message ? <Alert variant="success" className="mt-4"><AlertDescription>{message}</AlertDescription></Alert> : null}
      {error ? <Alert variant="destructive" className="mt-4"><AlertDescription>{error}</AlertDescription></Alert> : null}

      <Card>
        <CardContent className="p-0">
          {loading ? (
            <div className="py-8 text-center text-sm text-zinc-500">جاري تحميل المستندات…</div>
          ) : documents.length === 0 ? (
            <div className="py-12 text-center">
              <p className="text-sm text-zinc-500">لا توجد مستندات مفهرسة بعد.</p>
              {canEdit && <p className="mt-2 text-xs text-zinc-400">استخدم النموذج أعلاه لرفع أول مستند.</p>}
            </div>
          ) : (
            <ul className="divide-y divide-zinc-100">
              {documents.map((document) => (
                <li key={document.id} className="flex flex-wrap items-center justify-between gap-3 py-4 px-6 hover:bg-zinc-50/50">
                  <div className="min-w-0 flex-1">
                    <p className="font-semibold text-zinc-800">{document.title || document.filename}</p>
                    <p className="mt-1 break-all text-xs text-zinc-500" dir="ltr">{document.filename}</p>
                    <div className="mt-1 flex flex-wrap items-center gap-2">
                      <Badge variant="secondary" className="text-xs">{document.chunk_count} مقطعاً</Badge>
                      <Badge variant="outline" className="text-xs">{document.uploaded_by || 'نظام'}</Badge>
                    </div>
                  </div>
                  {canEdit ? (
                    <Button
                      variant="destructive"
                      size="sm"
                      onClick={() => void remove(document)}
                      className="gap-1"
                    >
                      حذف
                    </Button>
                  ) : null}
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>
    </section>
  )
}
