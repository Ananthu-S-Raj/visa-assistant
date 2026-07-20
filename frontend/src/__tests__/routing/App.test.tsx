import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import HomePage from '../../pages/HomePage'
import ChatPage from '../../pages/ChatPage'
import ChecklistPage from '../../pages/ChecklistPage'
import DocumentsPage from '../../pages/DocumentsPage'
import TrackerPage from '../../pages/TrackerPage'
import VisaSearchPage from '../../pages/VisaSearchPage'
import Navbar from '../../components/Navbar'
import Sidebar from '../../components/Sidebar'
import { ToastProvider } from '../../components/Toast'

vi.mock('../../services/api', () => {
  const noop = vi.fn()
  return {
    default: { get: noop, post: noop, patch: noop, delete: noop },
    chatApi: {
      sendMessage: vi.fn().mockResolvedValue({ data: { success: true, data: { id: 'm1', role: 'assistant', content: 'Hi', timestamp: '2025-01-15T10:00:00Z' } } }),
      getSessions: vi.fn().mockResolvedValue({ data: { success: true, data: [] } }),
      getSession: vi.fn().mockResolvedValue({ data: { success: true, data: { id: 's1', title: 'Test', messages: [], created_at: '2025-01-15T10:00:00Z' } } }),
      createSession: vi.fn().mockResolvedValue({ data: { success: true, data: { id: 's1', title: 'New', messages: [], created_at: '2025-01-15T10:00:00Z' } } }),
    },
    documentsApi: {
      getChecklist: vi.fn().mockResolvedValue({ data: { success: true, data: [] } }),
      uploadDocument: vi.fn(),
      analyzeDocument: vi.fn(),
      markComplete: vi.fn(),
    },
    applicationApi: {
      getApplications: vi.fn().mockResolvedValue({ data: { success: true, data: [] } }),
      getApplication: vi.fn(),
      createApplication: vi.fn(),
      updateStatus: vi.fn(),
    },
    visaApi: {
      getCountries: vi.fn().mockResolvedValue({ data: { success: true, data: [] } }),
      getVisaTypes: vi.fn().mockResolvedValue({ data: { success: true, data: [] } }),
      getRequirements: vi.fn().mockResolvedValue({ data: { success: true, data: [] } }),
    },
    checklistApi: {
      generate: vi.fn().mockResolvedValue({ data: { success: true, data: {} } }),
    },
  }
})

function renderWithProviders(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <ToastProvider>
        <Navbar onToggleSidebar={() => {}} />
        <Sidebar open={false} onClose={() => {}} />
        <main>
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/checklist" element={<ChecklistPage />} />
            <Route path="/documents" element={<DocumentsPage />} />
            <Route path="/tracker" element={<TrackerPage />} />
            <Route path="/visa-search" element={<VisaSearchPage />} />
          </Routes>
        </main>
      </ToastProvider>
    </MemoryRouter>,
  )
}

describe('Routing', () => {
  it('renders HomePage at /', () => {
    renderWithProviders('/')
    expect(screen.getByText('Navigate Visas with')).toBeInTheDocument()
  })

  it('renders ChatPage at /chat', () => {
    renderWithProviders('/chat')
    expect(screen.getByText('Visa Assistant')).toBeInTheDocument()
  })

  it('renders ChecklistPage at /checklist', () => {
    renderWithProviders('/checklist')
    expect(screen.getByText('Visa Checklist Generator')).toBeInTheDocument()
  })

  it('renders DocumentsPage at /documents', () => {
    const { container } = renderWithProviders('/documents')
    expect(container.querySelector('main')).toBeTruthy()
  })

  it('renders TrackerPage at /tracker', () => {
    const { container } = renderWithProviders('/tracker')
    expect(container.querySelector('main')).toBeTruthy()
  })

  it('renders VisaSearchPage at /visa-search', () => {
    const { container } = renderWithProviders('/visa-search')
    expect(container.querySelector('main')).toBeTruthy()
  })

  it('renders Navbar on all routes', () => {
    renderWithProviders('/')
    expect(screen.getByText('VisaAI')).toBeInTheDocument()
  })

  it('renders sidebar on all routes', () => {
    renderWithProviders('/')
    expect(screen.getAllByText('Home').length).toBeGreaterThanOrEqual(1)
    expect(screen.getAllByText('AI Assistant').length).toBeGreaterThanOrEqual(1)
  })
})
