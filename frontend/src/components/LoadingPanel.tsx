import { Card, CardContent } from './ui/card'

function Pulse({ className }: { className: string }) {
  return <div className={`animate-pulse rounded bg-zinc-200 ${className}`} />
}

export function LoadingPanel() {
  return (
    <Card className="mt-8 border-emerald-100 bg-emerald-50/30" aria-live="polite" aria-busy="true">
      <CardContent className="pt-6">
        <p className="text-sm font-medium text-emerald-800 mb-4">جاري البحث في المستندات…</p>
        <div className="space-y-3 rounded-xl border border-zinc-100 bg-zinc-50/80 p-5">
          <Pulse className="h-4 w-3/4" />
          <Pulse className="h-4 w-full" />
          <Pulse className="h-4 w-5/6" />
          <Pulse className="h-4 w-2/3" />
        </div>
      </CardContent>
    </Card>
  )
}
