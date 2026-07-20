import type { DocumentItem } from '../types'

interface DocumentCardProps {
  document: DocumentItem
  onToggle: (id: string) => void
  onUpload: (id: string, file: File) => void
}

export default function DocumentCard({ document, onToggle, onUpload }: DocumentCardProps) {
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) onUpload(document.id, file)
  }

  return (
    <div
      className={`group flex items-center justify-between rounded-xl border p-4 transition-all ${
        document.uploaded
          ? 'border-green-200 bg-green-50/50'
          : 'border-slate-200 bg-white hover:border-brand-200 hover:shadow-sm'
      }`}
    >
      <div className="flex items-center gap-3">
        <button
          onClick={() => onToggle(document.id)}
          className={`flex h-5 w-5 shrink-0 items-center justify-center rounded border-2 transition-colors ${
            document.uploaded
              ? 'border-green-500 bg-green-500 text-white'
              : 'border-slate-300 hover:border-brand-400'
          }`}
        >
          {document.uploaded && (
            <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
            </svg>
          )}
        </button>

        <div>
          <p
            className={`text-sm font-medium ${
              document.uploaded ? 'text-green-700 line-through' : 'text-slate-800'
            }`}
          >
            {document.name}
          </p>
          {document.file_name && (
            <p className="mt-0.5 text-xs text-slate-400">{document.file_name}</p>
          )}
        </div>
      </div>

      <div className="flex items-center gap-2">
        {document.required && (
          <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-medium text-amber-700">
            Required
          </span>
        )}
        <label className="cursor-pointer rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-600 opacity-0 transition-opacity group-hover:opacity-100 hover:bg-slate-50">
          Upload
          <input
            type="file"
            className="hidden"
            accept=".pdf,.jpg,.jpeg,.png"
            onChange={handleFileChange}
          />
        </label>
      </div>
    </div>
  )
}
