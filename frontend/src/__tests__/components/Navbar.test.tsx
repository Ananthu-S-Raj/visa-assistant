import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import Navbar from '../../components/Navbar'

function renderNavbar() {
  return render(
    <BrowserRouter>
      <Navbar onToggleSidebar={() => {}} />
    </BrowserRouter>,
  )
}

describe('Navbar', () => {
  it('renders the brand name', () => {
    renderNavbar()
    expect(screen.getByText('VisaAI')).toBeInTheDocument()
  })

  it('renders navigation links', () => {
    renderNavbar()
    expect(screen.getByText('Home')).toBeInTheDocument()
    expect(screen.getByText('AI Assistant')).toBeInTheDocument()
    expect(screen.getByText('Checklist')).toBeInTheDocument()
    expect(screen.getByText('Documents')).toBeInTheDocument()
    expect(screen.getByText('Tracker')).toBeInTheDocument()
    expect(screen.getByText('Visa Search')).toBeInTheDocument()
  })

  it('calls onToggleSidebar when hamburger is clicked', () => {
    const onToggle = vi.fn()
    render(
      <BrowserRouter>
        <Navbar onToggleSidebar={onToggle} />
      </BrowserRouter>,
    )
    const hamburger = screen.getByRole('button')
    hamburger.click()
    expect(onToggle).toHaveBeenCalled()
  })

  it('has correct links', () => {
    renderNavbar()
    const links = screen.getAllByRole('link')
    const hrefs = links.map((l) => l.getAttribute('href'))
    expect(hrefs).toContain('/')
    expect(hrefs).toContain('/chat')
    expect(hrefs).toContain('/checklist')
    expect(hrefs).toContain('/documents')
    expect(hrefs).toContain('/tracker')
    expect(hrefs).toContain('/visa-search')
  })
})

import { vi } from 'vitest'
