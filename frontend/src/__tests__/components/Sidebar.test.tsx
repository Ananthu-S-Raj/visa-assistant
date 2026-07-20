import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import Sidebar from '../../components/Sidebar'

function renderSidebar(open: boolean = false, onClose = vi.fn()) {
  return render(
    <BrowserRouter>
      <Sidebar open={open} onClose={onClose} />
    </BrowserRouter>,
  )
}

describe('Sidebar', () => {
  it('renders all navigation links', () => {
    renderSidebar()
    expect(screen.getByText('Home')).toBeInTheDocument()
    expect(screen.getByText('AI Assistant')).toBeInTheDocument()
    expect(screen.getByText('Checklist Generator')).toBeInTheDocument()
    expect(screen.getByText('Documents')).toBeInTheDocument()
    expect(screen.getByText('Application Tracker')).toBeInTheDocument()
    expect(screen.getByText('Visa Search')).toBeInTheDocument()
  })

  it('renders the help section', () => {
    renderSidebar()
    expect(screen.getByText('Need help?')).toBeInTheDocument()
    expect(screen.getByText('Start Chat')).toBeInTheDocument()
  })

  it('closes when a link is clicked', () => {
    const onClose = vi.fn()
    renderSidebar(true, onClose)
    fireEvent.click(screen.getByText('Home'))
    expect(onClose).toHaveBeenCalled()
  })

  it('has overlay when open', () => {
    renderSidebar(true)
    const overlay = document.querySelector('.fixed.inset-0')
    expect(overlay).toBeTruthy()
  })

  it('does not have overlay when closed', () => {
    renderSidebar(false)
    const overlay = document.querySelector('.fixed.inset-0.bg-black\\/30')
    expect(overlay).not.toBeInTheDocument()
  })
})
