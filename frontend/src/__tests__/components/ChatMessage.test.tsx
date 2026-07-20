import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import ChatMessageComponent from '../../components/ChatMessage'
import { mockChatMessage, mockUserMessage } from '../mocks/mockData'

function renderWithRouter(ui: React.ReactElement) {
  return render(<BrowserRouter>{ui}</BrowserRouter>)
}

describe('ChatMessage', () => {
  it('renders assistant message with AI avatar', () => {
    renderWithRouter(<ChatMessageComponent message={mockChatMessage} />)
    expect(screen.getByText('AI')).toBeInTheDocument()
    expect(screen.getByText(mockChatMessage.content)).toBeInTheDocument()
  })

  it('renders user message with U avatar', () => {
    renderWithRouter(<ChatMessageComponent message={mockUserMessage} />)
    expect(screen.getByText('U')).toBeInTheDocument()
    expect(screen.getByText(mockUserMessage.content)).toBeInTheDocument()
  })

  it('applies different styles for user vs assistant', () => {
    const { rerender } = renderWithRouter(<ChatMessageComponent message={mockChatMessage} />)
    const assistantBubble = screen.getByText(mockChatMessage.content).closest('div')!
    expect(assistantBubble.className).toContain('bg-slate-100')

    rerender(
      <BrowserRouter>
        <ChatMessageComponent message={mockUserMessage} />
      </BrowserRouter>,
    )
    const userBubble = screen.getByText(mockUserMessage.content).closest('div')!
    expect(userBubble.className).toContain('bg-brand-600')
  })

  it('formats the timestamp', () => {
    renderWithRouter(<ChatMessageComponent message={mockChatMessage} />)
    const timeElements = screen.getAllByText(/\d{1,2}:\d{2}/)
    expect(timeElements.length).toBeGreaterThanOrEqual(1)
  })
})
