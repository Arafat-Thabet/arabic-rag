import { useState } from 'react'
import { askQuestion } from '../lib/api'
import type { AskResponse } from '../types/api'
import { AnswerPanel } from './AnswerPanel'
import { ExampleQuestions } from './ExampleQuestions'
import { LoadingPanel } from './LoadingPanel'
import { QuestionForm } from './QuestionForm'

export function AskPage() {
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [answer, setAnswer] = useState<AskResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [hasSearched, setHasSearched] = useState(false)

  async function runSearch(text: string) {
    const trimmed = text.trim()
    if (!trimmed) return
    setQuestion(trimmed)
    setLoading(true)
    setError(null)
    setAnswer(null)
    setHasSearched(true)
    try {
      setAnswer(await askQuestion(trimmed))
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'حدث خطأ غير متوقع')
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      {!hasSearched && !loading ? <div className="rounded-xl border border-dashed border-emerald-200 bg-emerald-50/50 px-4 py-3 text-sm text-emerald-900/90">اكتب سؤالاً عن الإجازات أو ساعات العمل أو السياسات — أو اختر مثالاً أدناه.</div> : null}
      <h2 className="sr-only">نموذج السؤال</h2>
      <div className="mt-4"><QuestionForm value={question} loading={loading} onChange={setQuestion} onSubmit={() => void runSearch(question)} /></div>
      <div className="mt-5"><ExampleQuestions disabled={loading} onPick={(text) => void runSearch(text)} /></div>
      {loading ? <LoadingPanel /> : null}
      <AnswerPanel answer={loading ? null : answer} error={error} />
    </>
  )
}
