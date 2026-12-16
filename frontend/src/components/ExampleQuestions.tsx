import { Button } from './ui/button'

const EXAMPLES = [
  'كم عدد ايام الإجازة السنوية؟',
  'ما ساعات العمل الرسمية؟',
  'يُسمح بالعمل عن بُعد كم يوم في الأسبوع؟',
]

type ExampleQuestionsProps = {
  disabled: boolean
  onPick: (text: string) => void
}

export function ExampleQuestions({ disabled, onPick }: ExampleQuestionsProps) {
  return (
    <div className="space-y-2">
      <p className="text-xs font-medium text-zinc-500">أمثلة سريعة</p>
      <div className="flex flex-wrap gap-2">
        {EXAMPLES.map((example) => (
          <Button
            key={example}
            type="button"
            variant="outline"
            size="sm"
            disabled={disabled}
            onClick={() => onPick(example)}
            className="h-8 text-xs bg-emerald-50/80 border-emerald-200 text-emerald-900 hover:bg-emerald-100 hover:border-emerald-300"
          >
            {example}
          </Button>
        ))}
      </div>
    </div>
  )
}
