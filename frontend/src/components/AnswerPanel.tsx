import type { AskResponse } from '../types/api'
import { Alert, AlertDescription } from './ui/alert'
import { Badge } from './ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from './ui/card'
import { Separator } from './ui/separator'

type AnswerPanelProps = {
  answer: AskResponse | null
  error: string | null
}

export function AnswerPanel({ answer, error }: AnswerPanelProps) {
  if (error) {
    return <Alert variant="destructive" className="mt-8"><AlertDescription>{error}</AlertDescription></Alert>
  }
  if (!answer) return null

  return (
    <Card className="mt-8 border-emerald-100 bg-gradient-to-b from-emerald-50/30 to-white">
      <CardHeader className="pb-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle className="text-lg">الرد</CardTitle>
          <Badge variant="success" className="text-xs">{answer.source_file}</Badge>
        </div>
      </CardHeader>
      <CardContent className="pt-0">
        <div className="rounded-xl border border-zinc-100 bg-gradient-to-b from-white to-zinc-50/50 p-5">
          <p className="whitespace-pre-wrap text-sm leading-7 text-zinc-800">{answer.answer.trim()}</p>
        </div>
        <div className="mt-4 flex items-center justify-between">
          <Separator className="flex-1" />
          <span className="mx-4 text-xs text-zinc-400 font-mono">
            درجة الاسترجاع: {answer.score.toFixed(3)} · {answer.latency_ms} م.ث
          </span>
          <Separator className="flex-1" />
        </div>
      </CardContent>
    </Card>
  )
}
