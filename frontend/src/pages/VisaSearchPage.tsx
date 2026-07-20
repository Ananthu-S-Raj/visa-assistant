import { useEffect, useState } from 'react'
import type { VisaCountry, VisaType, VisaRequirement } from '../types'
import { visaApi } from '../services/api'
import { useToast } from '../components/Toast'
import LoadingSpinner from '../components/LoadingSpinner'

export default function VisaSearchPage() {
  const [countries, setCountries] = useState<VisaCountry[]>([])
  const [selectedCountry, setSelectedCountry] = useState<string>('')
  const [visaTypes, setVisaTypes] = useState<VisaType[]>([])
  const [selectedType, setSelectedType] = useState<string>('')
  const [requirements, setRequirements] = useState<VisaRequirement[]>([])
  const [loading, setLoading] = useState(true)
  const [loadingTypes, setLoadingTypes] = useState(false)
  const [loadingReqs, setLoadingReqs] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const { addToast } = useToast()

  useEffect(() => {
    visaApi
      .getCountries()
      .then(({ data: res }) => {
        if (res.success) setCountries(res.data)
      })
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed'
        setError(msg)
        addToast('error', msg)
      })
      .finally(() => setLoading(false))
  }, [addToast])

  useEffect(() => {
    if (!selectedCountry) {
      setVisaTypes([])
      setSelectedType('')
      setRequirements([])
      return
    }
    setLoadingTypes(true)
    setSelectedType('')
    setRequirements([])
    visaApi
      .getVisaTypes(selectedCountry)
      .then(({ data: res }) => {
        if (res.success) setVisaTypes(res.data)
      })
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed'
        setError(msg)
        addToast('error', msg)
      })
      .finally(() => setLoadingTypes(false))
  }, [selectedCountry, addToast])

  useEffect(() => {
    if (!selectedCountry || !selectedType) {
      setRequirements([])
      return
    }
    setLoadingReqs(true)
    visaApi
      .getRequirements(selectedCountry, selectedType)
      .then(({ data: res }) => {
        if (res.success) setRequirements(res.data)
      })
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed'
        setError(msg)
        addToast('error', msg)
      })
      .finally(() => setLoadingReqs(false))
  }, [selectedCountry, selectedType, addToast])

  if (loading) {
    return (
      <div className="flex h-[calc(100vh-4rem)] items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-4xl py-8">
      <h1 className="text-2xl font-bold text-slate-900">Visa Search</h1>
      <p className="mt-1 text-sm text-slate-500">
        Select a country and visa type to view detailed requirements.
      </p>

      {error && (
        <div className="mt-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          {error}
        </div>
      )}

      {/* Selectors */}
      <div className="mt-6 grid gap-4 sm:grid-cols-2">
        <div>
          <label className="mb-1.5 block text-sm font-medium text-slate-700">
            Country
          </label>
          <select
            value={selectedCountry}
            onChange={(e) => setSelectedCountry(e.target.value)}
            className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-800 focus:border-brand-400 focus:outline-none focus:ring-2 focus:ring-brand-100"
          >
            <option value="">Select a country</option>
            {countries.map((c) => (
              <option key={c.code} value={c.code}>
                {c.flag} {c.name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="mb-1.5 block text-sm font-medium text-slate-700">
            Visa Type
          </label>
          <select
            value={selectedType}
            onChange={(e) => setSelectedType(e.target.value)}
            disabled={!selectedCountry || loadingTypes}
            className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-800 focus:border-brand-400 focus:outline-none focus:ring-2 focus:ring-brand-100 disabled:opacity-50"
          >
            <option value="">
              {loadingTypes ? 'Loading...' : 'Select a visa type'}
            </option>
            {visaTypes.map((v) => (
              <option key={v.id} value={v.id}>
                {v.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Visa type details */}
      {selectedType && visaTypes.length > 0 && (
        (() => {
          const vt = visaTypes.find((v) => v.id === selectedType)
          if (!vt) return null
          return (
            <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-6">
              <h2 className="text-lg font-semibold text-slate-900">{vt.name}</h2>
              <p className="mt-1 text-sm text-slate-500">{vt.description}</p>
              <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-3">
                <InfoCard label="Processing Time" value={vt.processing_time} />
                <InfoCard label="Fee" value={vt.fee} />
                <InfoCard label="Type" value={vt.name} />
              </div>
            </div>
          )
        })()
      )}

      {/* Requirements */}
      {loadingReqs && (
        <div className="mt-6 flex justify-center py-8">
          <LoadingSpinner size="md" />
        </div>
      )}

      {!loadingReqs && requirements.length > 0 && (
        <div className="mt-6 space-y-4">
          <h2 className="text-lg font-semibold text-slate-900">Requirements</h2>
          {requirements.map((req) => (
            <div
              key={req.category}
              className="rounded-2xl border border-slate-200 bg-white p-5"
            >
              <h3 className="text-sm font-semibold text-slate-700 uppercase tracking-wide">
                {req.category}
              </h3>
              <ul className="mt-3 space-y-2">
                {req.items.map((item, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-slate-600">
                    <svg
                      className="mt-0.5 h-4 w-4 shrink-0 text-brand-500"
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                      />
                    </svg>
                    {item}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}

      {!selectedCountry && !loading && (
        <div className="mt-12 rounded-2xl border border-dashed border-slate-300 py-16 text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-slate-100">
            <svg className="h-8 w-8 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" />
            </svg>
          </div>
          <h2 className="text-lg font-semibold text-slate-700">Select a country above</h2>
          <p className="mt-1 text-sm text-slate-400">
            Choose a country to explore available visa types and requirements.
          </p>
        </div>
      )}
    </div>
  )
}

function InfoCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl bg-slate-50 p-3">
      <p className="text-[11px] font-medium text-slate-400 uppercase tracking-wide">{label}</p>
      <p className="mt-1 text-sm font-semibold text-slate-800">{value}</p>
    </div>
  )
}
