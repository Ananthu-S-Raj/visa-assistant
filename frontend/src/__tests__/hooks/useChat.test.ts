import { describe, it, expect, vi, beforeEach } from 'vitest'
import { renderHook, waitFor, act } from '@testing-library/react'
import { useChat } from '../../hooks/useChat'

const mockSendMessage = vi.fn().mockResolvedValue({
  data: { success: true, data: { id: 'msg-1', role: 'assistant', content: 'Hello!', timestamp: '2025-01-15T10:00:00Z' } },
})
const mockGetSessions = vi.fn().mockResolvedValue({ data: { success: true, data: [] } })
const mockGetSession = vi.fn().mockResolvedValue({
  data: { success: true, data: { id: 's1', title: 'Test', messages: [{ id: 'm1', role: 'user', content: 'Hi', timestamp: '2025-01-15T10:00:00Z' }], created_at: '2025-01-15T10:00:00Z' } },
})
const mockCreateSession = vi.fn().mockResolvedValue({ data: { success: true, data: { id: 's1', title: 'New', messages: [], created_at: '2025-01-15T10:00:00Z' } } })

vi.mock('../../services/api', () => ({
  chatApi: {
    sendMessage: (...args: any[]) => mockSendMessage(...args),
    getSessions: (...args: any[]) => mockGetSessions(...args),
    getSession: (...args: any[]) => mockGetSession(...args),
    createSession: (...args: any[]) => mockCreateSession(...args),
  },
  documentsApi: {},
  applicationApi: {},
  visaApi: {},
  checklistApi: {},
  default: {},
}))

beforeEach(() => {
  vi.clearAllMocks()
})

describe('useChat hook', () => {
  it('starts with empty messages', () => {
    const { result } = renderHook(() => useChat('session-1'))
    expect(result.current.messages).toEqual([])
    expect(result.current.loading).toBe(false)
    expect(result.current.error).toBeNull()
  })

  it('sends a message and adds response', async () => {
    const { result } = renderHook(() => useChat('session-1'))

    await act(async () => {
      await result.current.sendMessage('Hello')
    })

    expect(result.current.messages.length).toBe(2)
    expect(result.current.messages[0].role).toBe('user')
    expect(result.current.messages[1].role).toBe('assistant')
  })

  it('calls onError when send fails', async () => {
    const onError = vi.fn()
    mockSendMessage.mockRejectedValueOnce(new Error('Network error'))

    const { result } = renderHook(() => useChat('session-1', { onError }))

    await act(async () => {
      await result.current.sendMessage('Hello')
    })

    expect(onError).toHaveBeenCalledWith('Network error')
    expect(result.current.error).toBe('Network error')
  })

  it('loads session messages', async () => {
    const { result } = renderHook(() => useChat('session-1'))

    await act(async () => {
      await result.current.loadSession('session-001')
    })

    expect(result.current.messages.length).toBeGreaterThan(0)
  })
})
