import { useChecklist } from '../hooks/useChecklist'
import { useToast } from '../components/Toast'
import DocumentCard from '../components/DocumentCard'
import LoadingSpinner from '../components/LoadingSpinner'

export default function DocumentsPage() {
  const { addToast } = useToast()
  const { groups, loading, error, toggleComplete, uploadFile } = useChecklist(undefined, {
    onError: (msg) => addToast('error', msg),
  })

  const totalItems = groups.reduce((sum, g) => sum + g.items.length, 0)
  const completedItems = groups.reduce(
    (sum, g) => sum + g.items.filter((i) => i.uploaded).length,
    0,
  )
  const pct = totalItems > 0 ? Math.round((completedItems / totalItems) * 100) : 0

  if (loading) {
    return (
      <div className="flex h-[calc(100vh-4rem)] items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="mx-auto max-w-3xl py-12">
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          {error}
        </div>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-3xl py-8">
      <h1 className="text-2xl font-bold text-slate-900">Document Checklist</h1>
      <p className="mt-1 text-sm text-slate-500">
        Track and organize all required documents for your visa application.
      </p>

      {/* Progress */}
      <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-slate-700">Overall Progress</p>
            <p className="mt-0.5 text-xs text-slate-400">
              {completedItems} of {totalItems} documents ready
            </p>
          </div>
          <span className="text-2xl font-bold text-brand-600">{pct}%</span>
        </div>
        <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-100">
          <div
            className="h-full rounded-full bg-brand-600 transition-all duration-500"
            style={{ width: `${pct}%` }}
          />
        </div>

        <div className="mt-4 grid grid-cols-3 gap-3">
          <StatCard
            label="Completed"
            value={completedItems}
            color="text-green-600"
            bg="bg-green-50"
          />
          <StatCard
            label="Missing"
            value={totalItems - completedItems}
            color="text-amber-600"
            bg="bg-amber-50"
          />
          <StatCard
            label="Required"
            value={groups.reduce(
              (s, g) => s + g.items.filter((i) => i.required && !i.uploaded).length,
              0,
            )}
            color="text-red-600"
            bg="bg-red-50"
          />
        </div>
      </div>

      {/* Groups */}
      <div className="mt-6 space-y-6">
        {groups.map((group) => (
          <div key={group.title}>
            <h2 className="mb-3 text-sm font-semibold text-slate-700 uppercase tracking-wide">
              {group.title}
            </h2>
            <div className="space-y-2">
              {group.items.map((item) => (
                <DocumentCard
                  key={item.id}
                  document={item}
                  onToggle={toggleComplete}
                  onUpload={uploadFile}
                />
              ))}
            </div>
          </div>
        ))}
        {groups.length === 0 && (
          <div className="rounded-xl border border-dashed border-slate-300 py-12 text-center">
            <p className="text-sm text-slate-400">
              No documents found. Start a visa assessment first.
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

function StatCard({
  label,
  value,
  color,
  bg,
}: {
  label: string
  value: number
  color: string
  bg: string
}) {
  return (
    <div className={`rounded-xl ${bg} p-3 text-center`}>
      <p className={`text-xl font-bold ${color}`}>{value}</p>
      <p className="mt-0.5 text-[11px] font-medium text-slate-500">{label}</p>
    </div>
  )
}
