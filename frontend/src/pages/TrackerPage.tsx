import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import type { VisaApplication } from '../types'
import { applicationApi } from '../services/api'
import { useToast } from '../components/Toast'
import StatusTimeline from '../components/StatusTimeline'
import LoadingSpinner from '../components/LoadingSpinner'

const statusLabel: Record<string, string> = {
  not_started: 'Not Started',
  documents_gathering: 'Gathering Documents',
  submitted: 'Submitted',
  under_review: 'Under Review',
  interview_scheduled: 'Interview Scheduled',
  decision: 'Decision Pending',
  approved: 'Approved',
  rejected: 'Rejected',
}

const statusBadge: Record<string, string> = {
  not_started: 'bg-slate-100 text-slate-600',
  documents_gathering: 'bg-amber-100 text-amber-700',
  submitted: 'bg-blue-100 text-blue-700',
  under_review: 'bg-blue-100 text-blue-700',
  interview_scheduled: 'bg-purple-100 text-purple-700',
  decision: 'bg-indigo-100 text-indigo-700',
  approved: 'bg-green-100 text-green-700',
  rejected: 'bg-red-100 text-red-700',
}

export default function TrackerPage() {
  const [applications, setApplications] = useState<VisaApplication[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [expandedId, setExpandedId] = useState<string | null>(null)
  const { addToast } = useToast()

  useEffect(() => {
    applicationApi
      .getApplications()
      .then(({ data: res }) => {
        if (res.success) setApplications(res.data)
      })
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed to load'
        setError(msg)
        addToast('error', msg)
      })
      .finally(() => setLoading(false))
  }, [addToast])

  if (loading) {
    return (
      <div className="flex h-[calc(100vh-4rem)] items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-4xl py-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Application Tracker</h1>
          <p className="mt-1 text-sm text-slate-500">
            Monitor your visa application progress.
          </p>
        </div>
        <Link
          to="/visa-search"
          className="rounded-xl bg-brand-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-brand-700"
        >
          New Application
        </Link>
      </div>

      {error && (
        <div className="mt-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          {error}
        </div>
      )}

      {applications.length === 0 && !error ? (
        <div className="mt-12 rounded-2xl border border-dashed border-slate-300 py-16 text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-slate-100">
            <svg className="h-8 w-8 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <h2 className="text-lg font-semibold text-slate-700">No applications yet</h2>
          <p className="mt-1 text-sm text-slate-400">
            Start a visa search to create your first application.
          </p>
          <Link
            to="/visa-search"
            className="mt-4 inline-block rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-brand-700"
          >
            Search Visas
          </Link>
        </div>
      ) : (
        <div className="mt-6 space-y-4">
          {applications.map((app) => {
            const expanded = expandedId === app.id
            return (
              <div
                key={app.id}
                className="rounded-2xl border border-slate-200 bg-white transition hover:shadow-sm"
              >
                <button
                  onClick={() => setExpandedId(expanded ? null : app.id)}
                  className="flex w-full items-center justify-between p-5 text-left"
                >
                  <div className="flex items-center gap-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-brand-50 text-lg">
                      {app.country.slice(0, 2).toUpperCase()}
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-slate-900">
                        {app.visa_type} &mdash; {app.country}
                      </p>
                      <p className="mt-0.5 text-xs text-slate-400">
                        Submitted{' '}
                        {new Date(app.submitted_at).toLocaleDateString('en-US', {
                          month: 'short',
                          day: 'numeric',
                          year: 'numeric',
                        })}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span
                      className={`rounded-full px-3 py-1 text-xs font-medium ${
                        statusBadge[app.status] ?? 'bg-slate-100 text-slate-600'
                      }`}
                    >
                      {statusLabel[app.status] ?? app.status}
                    </span>
                    <svg
                      className={`h-5 w-5 text-slate-400 transition-transform ${
                        expanded ? 'rotate-180' : ''
                      }`}
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                    >
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                    </svg>
                  </div>
                </button>

                {expanded && (
                  <div className="border-t border-slate-100 px-5 py-5">
                    <StatusTimeline events={app.timeline} />
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
