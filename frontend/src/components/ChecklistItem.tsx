import type { DocumentItem } from '../types'

interface ChecklistItemProps {
  item: DocumentItem
  onToggle: (id: string) => void
}

export default function ChecklistItem({ item, onToggle }: ChecklistItemProps) {
  return (
    <div className="flex items-center gap-3 py-2">
      <button
        onClick={() => onToggle(item.id)}
        className={`flex h-5 w-5 shrink-0 items-center justify-center rounded border-2 transition-colors ${
          item.uploaded
            ? 'border-green-500 bg-green-500 text-white'
            : 'border-slate-300 hover:border-brand-400'
        }`}
      >
        {item.uploaded && (
          <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
          </svg>
        )}
      </button>

      <div className="flex-1">
        <span
          className={`text-sm ${
            item.uploaded ? 'text-slate-400 line-through' : 'text-slate-700'
          }`}
        >
          {item.name}
        </span>
      </div>

      {item.required && !item.uploaded && (
        <span className="text-[10px] font-medium text-amber-600">Required</span>
      )}
    </div>
  )
}
