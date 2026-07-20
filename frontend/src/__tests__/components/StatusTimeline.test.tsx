import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import StatusTimeline from '../../components/StatusTimeline'
import { mockTimelineEvents } from '../mocks/mockData'

describe('StatusTimeline', () => {
  it('renders all events', () => {
    render(<StatusTimeline events={mockTimelineEvents} />)
    expect(screen.getByText('Application Started')).toBeInTheDocument()
    expect(screen.getByText('Documents Gathering')).toBeInTheDocument()
    expect(screen.getByText('Application Submitted')).toBeInTheDocument()
    expect(screen.getByText('Under Review')).toBeInTheDocument()
  })

  it('renders event descriptions', () => {
    render(<StatusTimeline events={mockTimelineEvents} />)
    expect(screen.getByText('Process initiated.')).toBeInTheDocument()
    expect(screen.getByText('Collecting documents.')).toBeInTheDocument()
  })

  it('renders dates', () => {
    render(<StatusTimeline events={mockTimelineEvents} />)
    const dateElements = screen.getAllByText(/Jan \d+, 2025/)
    expect(dateElements.length).toBeGreaterThanOrEqual(1)
  })

  it('applies completed styling to completed events', () => {
    render(<StatusTimeline events={mockTimelineEvents} />)
    const completedTitle = screen.getByText('Application Started')
    expect(completedTitle.className).toContain('text-slate-900')
  })

  it('applies uncompleted styling to pending events', () => {
    render(<StatusTimeline events={mockTimelineEvents} />)
    const pendingTitle = screen.getByText('Application Submitted')
    expect(pendingTitle.className).toContain('text-slate-400')
  })

  it('renders empty without crashing', () => {
    const { container } = render(<StatusTimeline events={[]} />)
    expect(container.firstChild).toBeTruthy()
  })
})
