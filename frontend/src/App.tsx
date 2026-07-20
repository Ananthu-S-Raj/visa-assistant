import { useState } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { ToastProvider } from './components/Toast'
import { ErrorBoundary } from './components/ErrorBoundary'
import Navbar from './components/Navbar'
import Sidebar from './components/Sidebar'
import HomePage from './pages/HomePage'
import ChatPage from './pages/ChatPage'
import ChecklistPage from './pages/ChecklistPage'
import DocumentsPage from './pages/DocumentsPage'
import TrackerPage from './pages/TrackerPage'
import VisaSearchPage from './pages/VisaSearchPage'
import NotFoundPage from './pages/NotFoundPage'

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <BrowserRouter>
      <ToastProvider>
        <ErrorBoundary>
          <div className="min-h-screen bg-slate-50">
            <Navbar onToggleSidebar={() => setSidebarOpen((o) => !o)} />
            <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

            <main className="pt-16 lg:pl-64">
              <div className="px-4 sm:px-6 lg:px-8">
                <Routes>
                  <Route path="/" element={<HomePage />} />
                  <Route path="/chat" element={<ChatPage />} />
                  <Route path="/checklist" element={<ChecklistPage />} />
                  <Route path="/documents" element={<DocumentsPage />} />
                  <Route path="/tracker" element={<TrackerPage />} />
                  <Route path="/visa-search" element={<VisaSearchPage />} />
                  <Route path="*" element={<NotFoundPage />} />
                </Routes>
              </div>
            </main>
          </div>
        </ErrorBoundary>
      </ToastProvider>
    </BrowserRouter>
  )
}
