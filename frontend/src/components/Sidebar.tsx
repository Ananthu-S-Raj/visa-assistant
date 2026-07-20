import { Link, useLocation } from 'react-router-dom'

interface SidebarProps {
  open: boolean
  onClose: () => void
}

const links = [
  { to: '/', label: 'Home' },
  { to: '/chat', label: 'AI Assistant' },
  { to: '/checklist', label: 'Checklist Generator' },
  { to: '/documents', label: 'Documents' },
  { to: '/tracker', label: 'Application Tracker' },
  { to: '/visa-search', label: 'Visa Search' },
]

export default function Sidebar({ open, onClose }: SidebarProps) {
  const { pathname } = useLocation()

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-40 bg-black/30 lg:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed top-16 left-0 z-40 h-[calc(100vh-4rem)] w-64 border-r border-slate-200 bg-white transition-transform duration-200
          ${open ? 'translate-x-0' : '-translate-x-full'}
          lg:translate-x-0`}
      >
        <nav className="flex flex-col gap-1 p-4">
          {links.map((link) => {
            const active = pathname === link.to
            return (
              <Link
                key={link.to}
                to={link.to}
                onClick={onClose}
                className={`rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                  active
                    ? 'bg-brand-50 text-brand-700'
                    : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                }`}
              >
                {link.label}
              </Link>
            )
          })}
        </nav>

        <div className="absolute bottom-4 left-4 right-4">
          <div className="rounded-xl bg-slate-50 p-4">
            <p className="text-xs font-medium text-slate-500">Need help?</p>
            <p className="mt-1 text-xs text-slate-400">
              Ask our AI assistant any visa-related question.
            </p>
            <Link
              to="/chat"
              onClick={onClose}
              className="mt-3 block rounded-lg bg-brand-600 px-3 py-2 text-center text-xs font-medium text-white hover:bg-brand-700"
            >
              Start Chat
            </Link>
          </div>
        </div>
      </aside>
    </>
  )
}
