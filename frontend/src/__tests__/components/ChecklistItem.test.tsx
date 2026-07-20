import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import ChecklistItem from '../../components/ChecklistItem'
import { mockDocumentItem, mockUploadedDocument } from '../mocks/mockData'

describe('ChecklistItem', () => {
  it('renders document name', () => {
    render(<ChecklistItem item={mockDocumentItem} onToggle={vi.fn()} />)
    expect(screen.getByText(mockDocumentItem.name)).toBeInTheDocument()
  })

  it('shows Required badge for required unuploaded items', () => {
    render(<ChecklistItem item={mockDocumentItem} onToggle={vi.fn()} />)
    expect(screen.getByText('Required')).toBeInTheDocument()
  })

  it('hides Required badge for uploaded items', () => {
    render(<ChecklistItem item={mockUploadedDocument} onToggle={vi.fn()} />)
    expect(screen.queryByText('Required')).not.toBeInTheDocument()
  })

  it('calls onToggle when checkbox is clicked', () => {
    const onToggle = vi.fn()
    render(<ChecklistItem item={mockDocumentItem} onToggle={onToggle} />)
    const button = screen.getByRole('button')
    fireEvent.click(button)
    expect(onToggle).toHaveBeenCalledWith(mockDocumentItem.id)
  })

  it('applies line-through for uploaded items', () => {
    render(<ChecklistItem item={mockUploadedDocument} onToggle={vi.fn()} />)
    const nameEl = screen.getByText(mockUploadedDocument.name)
    expect(nameEl.className).toContain('line-through')
  })

  it('does not show Required badge for non-required items', () => {
    const optional = { ...mockDocumentItem, required: false }
    render(<ChecklistItem item={optional} onToggle={vi.fn()} />)
    expect(screen.queryByText('Required')).not.toBeInTheDocument()
  })
})
