import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import DocumentCard from '../../components/DocumentCard'
import { mockDocumentItem, mockUploadedDocument } from '../mocks/mockData'

describe('DocumentCard', () => {
  it('renders document name', () => {
    render(
      <DocumentCard
        document={mockDocumentItem}
        onToggle={vi.fn()}
        onUpload={vi.fn()}
      />,
    )
    expect(screen.getByText(mockDocumentItem.name)).toBeInTheDocument()
  })

  it('shows Required badge for required documents', () => {
    render(
      <DocumentCard
        document={mockDocumentItem}
        onToggle={vi.fn()}
        onUpload={vi.fn()}
      />,
    )
    expect(screen.getByText('Required')).toBeInTheDocument()
  })

  it('shows uploaded file name when available', () => {
    render(
      <DocumentCard
        document={mockUploadedDocument}
        onToggle={vi.fn()}
        onUpload={vi.fn()}
      />,
    )
    expect(screen.getByText('insurance.pdf')).toBeInTheDocument()
  })

  it('calls onToggle when checkbox is clicked', () => {
    const onToggle = vi.fn()
    render(
      <DocumentCard
        document={mockDocumentItem}
        onToggle={onToggle}
        onUpload={vi.fn()}
      />,
    )
    const checkbox = screen.getAllByRole('button')[0]
    fireEvent.click(checkbox)
    expect(onToggle).toHaveBeenCalledWith(mockDocumentItem.id)
  })

  it('applies green styling for uploaded documents', () => {
    render(
      <DocumentCard
        document={mockUploadedDocument}
        onToggle={vi.fn()}
        onUpload={vi.fn()}
      />,
    )
    const card = screen.getByText(mockUploadedDocument.name).closest('.group')!
    expect(card.className).toContain('border-green-200')
  })

  it('calls onUpload when file is selected', () => {
    const onUpload = vi.fn()
    render(
      <DocumentCard
        document={mockDocumentItem}
        onToggle={vi.fn()}
        onUpload={onUpload}
      />,
    )
    const input = document.querySelector('input[type="file"]')!
    const file = new File(['test'], 'passport.pdf', { type: 'application/pdf' })
    Object.defineProperty(input, 'files', { value: [file] })
    fireEvent.change(input)
    expect(onUpload).toHaveBeenCalledWith(mockDocumentItem.id, file)
  })
})
