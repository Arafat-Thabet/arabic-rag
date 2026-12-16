import { Button } from './ui/button'
import { Label } from './ui/label'
import { Textarea } from './ui/textarea'

type QuestionFormProps = {
  value: string
  loading: boolean
  onChange: (value: string) => void
  onSubmit: () => void
}

export function QuestionForm({ value, loading, onChange, onSubmit }: QuestionFormProps) {
  return (
    <form className="space-y-4" onSubmit={(event) => { event.preventDefault(); onSubmit() }}>
      <div className="space-y-2">
        <Label htmlFor="question">سؤالك</Label>
        <Textarea
          id="question"
          name="question"
          rows={4}
          required
          value={value}
          onChange={(event) => onChange(event.target.value)}
          placeholder="مثال: كم يوم إجازة سنوية؟"
          className="min-h-[120px] text-base leading-relaxed"
        />
      </div>
      <Button type="submit" className="w-full sm:w-auto sm:min-w-32" disabled={loading || value.trim().length === 0}>
        {loading ? 'جاري البحث…' : 'أرسل'}
      </Button>
    </form>
  )
}
