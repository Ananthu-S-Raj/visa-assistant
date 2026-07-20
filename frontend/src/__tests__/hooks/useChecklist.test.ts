import { describe, it, expect, vi, beforeEach } from 'vitest'
import { renderHook, waitFor, act } from '@testing-library/react'
import { useChecklist } from '../../hooks/useChecklist'

const mockGetChecklist = vi.fn().mockResolvedValue({
  data: {
    success: true,
    data: [
      { id: 'doc-1', name: 'Valid Passport', category: 'Identity Documents', required: true, uploaded: false },
      { id: 'doc-2', name: 'Travel Insurance', category: 'Insurance', required: true, uploaded: true },
    ],
  },
})
const mockMarkComplete = vi.fn().mockResolvedValue({
  data: { success: true, data: { id: 'doc-1', name: 'Valid Passport', category: 'Identity Documents', required: true, uploaded: true } },
})
const mockUploadDocument = vi.fn().mockResolvedValue({
  data: { success: true, data: { id: 'doc-1', name: 'Valid Passport', category: 'Identity Documents', required: true, uploaded: true, file_name: 'passport.pdf' } },
})

vi.mock('../../services/api', () => ({
  documentsApi: {
    getChecklist: (...args: any[]) => mockGetChecklist(...args),
    markComplete: (...args: any[]) => mockMarkComplete(...args),
    uploadDocument: (...args: any[]) => mockUploadDocument(...args),
  },
  chatApi: {},
  applicationApi: {},
  visaApi: {},
  checklistApi: {},
  default: {},
}))

beforeEach(() => {
  vi.clearAllMocks()
})

describe('useChecklist hook', () => {
  it('loads checklist on mount', async () => {
    const { result } = renderHook(() => useChecklist())

    await waitFor(() => {
      expect(result.current.loading).toBe(false)
    })

    expect(result.current.groups.length).toBeGreaterThan(0)
  })

  it('groups items by category', async () => {
    const { result } = renderHook(() => useChecklist())

    await waitFor(() => {
      expect(result.current.loading).toBe(false)
    })

    const categories = result.current.groups.map((g) => g.title)
    expect(categories).toContain('Identity Documents')
  })

  it('toggleComplete flips uploaded state', async () => {
    const { result } = renderHook(() => useChecklist())

    await waitFor(() => {
      expect(result.current.loading).toBe(false)
    })

    const docId = result.current.groups[0].items[0].id
    const initial = result.current.groups[0].items.find((i) => i.id === docId)?.uploaded

    await act(async () => {
      await result.current.toggleComplete(docId)
    })

    const updated = result.current.groups[0].items.find((i) => i.id === docId)?.uploaded
    expect(updated).toBe(!initial)
  })
})
