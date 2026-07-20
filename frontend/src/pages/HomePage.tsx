import { Link } from 'react-router-dom'

const features = [
  {
    title: 'AI-Powered Guidance',
    description: 'Get instant answers about visa requirements, processing times, and documentation from our intelligent assistant.',
    icon: '1',
  },
  {
    title: 'Document Checklist',
    description: 'Never miss a document. Track what you have and what you still need for your specific visa application.',
    icon: '2',
  },
  {
    title: 'Application Tracker',
    description: 'Monitor your visa application status in real-time with a visual timeline of every milestone.',
    icon: '3',
  },
  {
    title: 'Visa Intelligence',
    description: 'Search visa types, fees, and requirements for 190+ countries in one unified database.',
    icon: '4',
  },
]

export default function HomePage() {
  return (
    <div className="mx-auto max-w-5xl">
      {/* Hero */}
      <section className="flex flex-col items-center py-16 text-center lg:py-24">
        <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-brand-50 px-4 py-1.5 text-xs font-medium text-brand-700">
          <span className="h-1.5 w-1.5 rounded-full bg-brand-500" />
          Powered by AI
        </div>
        <h1 className="text-4xl font-extrabold tracking-tight text-slate-900 lg:text-6xl">
          Navigate Visas with
          <span className="text-brand-600"> Confidence</span>
        </h1>
        <p className="mt-5 max-w-xl text-lg text-slate-500">
          Your intelligent travel document assistant. Get personalized visa guidance,
          track applications, and never miss a required document.
        </p>
        <div className="mt-8 flex gap-3">
          <Link
            to="/visa-search"
            className="rounded-xl bg-brand-600 px-6 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-700 hover:shadow-md"
          >
            Start Visa Assessment
          </Link>
          <Link
            to="/chat"
            className="rounded-xl border border-slate-200 bg-white px-6 py-3 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
          >
            Ask AI Assistant
          </Link>
        </div>
      </section>

      {/* Features grid */}
      <section className="pb-20">
        <div className="grid gap-4 sm:grid-cols-2">
          {features.map((f) => (
            <div
              key={f.title}
              className="rounded-2xl border border-slate-200 bg-white p-6 transition hover:shadow-md"
            >
              <div className="mb-3 flex h-10 w-10 items-center justify-center rounded-xl bg-brand-100 text-sm font-bold text-brand-700">
                {f.icon}
              </div>
              <h3 className="text-base font-semibold text-slate-900">{f.title}</h3>
              <p className="mt-1.5 text-sm leading-relaxed text-slate-500">
                {f.description}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* Stats */}
      <section className="grid grid-cols-2 gap-4 pb-20 sm:grid-cols-4">
        {[
          ['190+', 'Countries'],
          ['50+', 'Visa Types'],
          ['10k+', 'Applications'],
          ['99%', 'Accuracy'],
        ].map(([value, label]) => (
          <div
            key={label}
            className="rounded-2xl border border-slate-200 bg-white p-5 text-center"
          >
            <p className="text-2xl font-bold text-brand-600">{value}</p>
            <p className="mt-1 text-xs text-slate-500">{label}</p>
          </div>
        ))}
      </section>
    </div>
  )
}
