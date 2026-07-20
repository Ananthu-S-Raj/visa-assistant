import { useState } from 'react'
import type {
  ChecklistData,
  ChecklistDocument,
  ChecklistRequest,
  ChecklistWarning,
  ChecklistApplicationStep,
} from '../types'
import { checklistApi } from '../services/api'
import { useToast } from '../components/Toast'
import LoadingSpinner from '../components/LoadingSpinner'

const VISA_TYPES = [
  { value: 'tourist', label: 'Tourist / Visitor' },
  { value: 'business', label: 'Business' },
  { value: 'student', label: 'Student' },
  { value: 'work', label: 'Work / Employment' },
  { value: 'transit', label: 'Transit' },
  { value: 'medical', label: 'Medical' },
  { value: 'family', label: 'Family / Dependent' },
]

const COUNTRIES = [
  { code: 'US', label: 'United States' },
  { code: 'GB', label: 'United Kingdom' },
  { code: 'CA', label: 'Canada' },
  { code: 'DE', label: 'Germany' },
  { code: 'FR', label: 'France' },
  { code: 'AU', label: 'Australia' },
  { code: 'JP', label: 'Japan' },
  { code: 'IN', label: 'India' },
  { code: 'CN', label: 'China' },
  { code: 'BR', label: 'Brazil' },
  { code: 'MX', label: 'Mexico' },
  { code: 'SG', label: 'Singapore' },
  { code: 'KR', label: 'South Korea' },
  { code: 'IT', label: 'Italy' },
  { code: 'ES', label: 'Spain' },
  { code: 'NL', label: 'Netherlands' },
  { code: 'SE', label: 'Sweden' },
  { code: 'CH', label: 'Switzerland' },
  { code: 'PT', label: 'Portugal' },
  { code: 'IE', label: 'Ireland' },
  { code: 'NZ', label: 'New Zealand' },
  { code: 'AE', label: 'United Arab Emirates' },
  { code: 'ZA', label: 'South Africa' },
  { code: 'NG', label: 'Nigeria' },
  { code: 'KE', label: 'Kenya' },
  { code: 'TH', label: 'Thailand' },
  { code: 'PH', label: 'Philippines' },
  { code: 'MY', label: 'Malaysia' },
  { code: 'ID', label: 'Indonesia' },
  { code: 'VN', label: 'Vietnam' },
  { code: 'EG', label: 'Egypt' },
  { code: 'PK', label: 'Pakistan' },
  { code: 'BD', label: 'Bangladesh' },
  { code: 'TR', label: 'Turkey' },
  { code: 'PL', label: 'Poland' },
  { code: 'AT', label: 'Austria' },
  { code: 'BE', label: 'Belgium' },
  { code: 'DK', label: 'Denmark' },
  { code: 'FI', label: 'Finland' },
  { code: 'NO', label: 'Norway' },
]

const severityStyles: Record<string, string> = {
  info: 'border-blue-200 bg-blue-50 text-blue-700',
  warning: 'border-amber-200 bg-amber-50 text-amber-700',
  critical: 'border-red-200 bg-red-50 text-red-700',
}

export default function ChecklistPage() {
  const { addToast } = useToast()
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<ChecklistData | null>(null)

  const [nationality, setNationality] = useState('')
  const [destination, setDestination] = useState('')
  const [visaType, setVisaType] = useState('')
  const [purpose, setPurpose] = useState('')
  const [duration, setDuration] = useState('')

  const canSubmit = nationality && destination && visaType && purpose && duration

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!canSubmit || loading) return

    setLoading(true)
    setResult(null)

    const request: ChecklistRequest = {
      nationality,
      destination_country: destination,
      visa_type: visaType,
      travel_purpose: purpose,
      duration_days: parseInt(duration, 10),
    }

    try {
      const { data: res } = await checklistApi.generate(request)
      if (res.success) {
        setResult(res.data)
        addToast('success', 'Checklist generated successfully')
      }
    } catch (err) {
      addToast('error', err instanceof Error ? err.message : 'Failed to generate checklist')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-4xl py-8">
      <h1 className="text-2xl font-bold text-slate-900">Visa Checklist Generator</h1>
      <p className="mt-1 text-sm text-slate-500">
        Get a personalized document checklist based on your travel profile.
      </p>

      {/* Form */}
      <form onSubmit={handleSubmit} className="mt-6 rounded-2xl border border-slate-200 bg-white p-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Nationality">
            <select value={nationality} onChange={(e) => setNationality(e.target.value)} className={selectClass}>
              <option value="">Select nationality</option>
              {COUNTRIES.map((c) => (
                <option key={c.code} value={c.code}>{c.label}</option>
              ))}
            </select>
          </Field>

          <Field label="Destination Country">
            <select value={destination} onChange={(e) => setDestination(e.target.value)} className={selectClass}>
              <option value="">Select destination</option>
              {COUNTRIES.map((c) => (
                <option key={c.code} value={c.code}>{c.label}</option>
              ))}
            </select>
          </Field>

          <Field label="Visa Type">
            <select value={visaType} onChange={(e) => setVisaType(e.target.value)} className={selectClass}>
              <option value="">Select visa type</option>
              {VISA_TYPES.map((v) => (
                <option key={v.value} value={v.value}>{v.label}</option>
              ))}
            </select>
          </Field>

          <Field label="Duration (days)">
            <input
              type="number"
              min={1}
              max={3650}
              value={duration}
              onChange={(e) => setDuration(e.target.value)}
              placeholder="e.g. 30"
              className={inputClass}
            />
          </Field>

          <div className="sm:col-span-2">
            <Field label="Travel Purpose">
              <input
                type="text"
                value={purpose}
                onChange={(e) => setPurpose(e.target.value)}
                placeholder="e.g. Vacation, Conference, Studies..."
                className={inputClass}
              />
            </Field>
          </div>
        </div>

        <div className="mt-5 flex items-center gap-4">
          <button
            type="submit"
            disabled={!canSubmit || loading}
            className="rounded-xl bg-brand-600 px-6 py-2.5 text-sm font-semibold text-white transition hover:bg-brand-700 disabled:opacity-40"
          >
            {loading ? 'Generating...' : 'Generate Checklist'}
          </button>
          {loading && <LoadingSpinner size="sm" />}
        </div>
      </form>

      {/* Results */}
      {result && <ChecklistResults data={result} />}
    </div>
  )
}

/* ------------------------------------------------------------------ */
/* Results                                                             */
/* ------------------------------------------------------------------ */

function ChecklistResults({ data }: { data: ChecklistData }) {
  const { profile_summary: p, required_documents, optional_documents, warnings, application_steps } = data

  return (
    <div className="mt-8 space-y-6">
      {/* Profile summary */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Profile Summary</h2>
        <div className="mt-3 grid grid-cols-2 gap-4 sm:grid-cols-4">
          <SummaryCard label="Nationality" value={`${p.nationality} (${p.nationality_code})`} />
          <SummaryCard label="Destination" value={`${p.destination} (${p.destination_code})`} />
          <SummaryCard label="Visa Type" value={p.visa_type} />
          <SummaryCard label="Duration" value={p.duration_label} />
        </div>
        <div className="mt-3 grid grid-cols-3 gap-4">
          <SummaryCard label="Processing Time" value={data.estimated_processing_time} />
          <SummaryCard label="Estimated Cost" value={data.estimated_cost} />
          <SummaryCard label="Stay Category" value={p.stay_category === 'short_stay' ? 'Short Stay' : 'Long Stay'} />
        </div>
      </div>

      {/* Warnings */}
      {warnings.length > 0 && (
        <div className="space-y-2">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Warnings</h2>
          {warnings.map((w, i) => (
            <WarningCard key={i} warning={w} />
          ))}
        </div>
      )}

      {/* Required documents */}
      <div>
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
          Required Documents ({required_documents.length})
        </h2>
        <div className="mt-3 space-y-2">
          {required_documents.map((doc, i) => (
            <DocumentCard key={i} doc={doc} />
          ))}
        </div>
      </div>

      {/* Optional documents */}
      {optional_documents.length > 0 && (
        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
            Optional Documents ({optional_documents.length})
          </h2>
          <div className="mt-3 space-y-2">
            {optional_documents.map((doc, i) => (
              <DocumentCard key={i} doc={doc} />
            ))}
          </div>
        </div>
      )}

      {/* Application steps */}
      <div>
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Application Steps</h2>
        <div className="mt-3 space-y-3">
          {application_steps.map((step) => (
            <StepCard key={step.order} step={step} />
          ))}
        </div>
      </div>
    </div>
  )
}

/* ------------------------------------------------------------------ */
/* Sub-components                                                      */
/* ------------------------------------------------------------------ */

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="mb-1.5 block text-sm font-medium text-slate-700">{label}</label>
      {children}
    </div>
  )
}

function SummaryCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl bg-slate-50 p-3">
      <p className="text-[11px] font-medium uppercase tracking-wide text-slate-400">{label}</p>
      <p className="mt-1 text-sm font-semibold text-slate-800">{value}</p>
    </div>
  )
}

function DocumentCard({ doc }: { doc: ChecklistDocument }) {
  const categoryColors: Record<string, string> = {
    Identity: 'bg-blue-100 text-blue-700',
    Application: 'bg-purple-100 text-purple-700',
    Financial: 'bg-green-100 text-green-700',
    Academic: 'bg-amber-100 text-amber-700',
    Supporting: 'bg-slate-100 text-slate-600',
    Health: 'bg-red-100 text-red-700',
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 transition hover:shadow-sm">
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1">
          <div className="flex items-center gap-2">
            <h3 className="text-sm font-semibold text-slate-800">{doc.name}</h3>
            <span className={`rounded-full px-2 py-0.5 text-[10px] font-medium ${categoryColors[doc.category] ?? 'bg-slate-100 text-slate-600'}`}>
              {doc.category}
            </span>
          </div>
          {doc.description && (
            <p className="mt-1 text-xs text-slate-500">{doc.description}</p>
          )}
          {doc.tips.length > 0 && (
            <ul className="mt-2 space-y-1">
              {doc.tips.map((tip, i) => (
                <li key={i} className="flex items-start gap-1.5 text-xs text-slate-500">
                  <svg className="mt-0.5 h-3 w-3 shrink-0 text-brand-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                  {tip}
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  )
}

function WarningCard({ warning }: { warning: ChecklistWarning }) {
  return (
    <div className={`flex items-start gap-3 rounded-xl border px-4 py-3 ${severityStyles[warning.severity] ?? severityStyles.info}`}>
      <svg className="mt-0.5 h-5 w-5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={1.5}
          d={
            warning.severity === 'critical'
              ? 'M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z'
              : warning.severity === 'warning'
              ? 'M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z'
              : 'M11.25 11.25l.041-.02a.75.75 0 011.063.852l-.708 2.836a.75.75 0 001.063.853l.041-.021M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-9-3.75h.008v.008H12V8.25z'
          }
        />
      </svg>
      <p className="text-sm leading-snug">{warning.message}</p>
    </div>
  )
}

function StepCard({ step }: { step: ChecklistApplicationStep }) {
  return (
    <div className="flex gap-4 rounded-xl border border-slate-200 bg-white p-4">
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-brand-100 text-sm font-bold text-brand-700">
        {step.order}
      </div>
      <div className="flex-1">
        <div className="flex items-center justify-between gap-2">
          <h3 className="text-sm font-semibold text-slate-800">{step.title}</h3>
          {step.estimated_time && (
            <span className="shrink-0 rounded-full bg-slate-100 px-2.5 py-0.5 text-[10px] font-medium text-slate-600">
              {step.estimated_time}
            </span>
          )}
        </div>
        <p className="mt-1 text-xs text-slate-500">{step.description}</p>
      </div>
    </div>
  )
}

/* ------------------------------------------------------------------ */
/* Shared classes                                                      */
/* ------------------------------------------------------------------ */

const selectClass =
  'w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-800 focus:border-brand-400 focus:outline-none focus:ring-2 focus:ring-brand-100'

const inputClass =
  'w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-800 placeholder:text-slate-400 focus:border-brand-400 focus:outline-none focus:ring-2 focus:ring-brand-100'
