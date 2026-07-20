import { vi } from 'vitest'
import type { ApiResponse, ChatMessage, ChatSession, DocumentItem, VisaApplication, VisaCountry, VisaType, VisaRequirement, ChecklistData } from '../../types'
import {
  mockChatMessage,
  mockChatSession,
  mockDocumentItems,
  mockVisaApplication,
  mockVisaCountries,
  mockVisaTypes,
  mockVisaRequirements,
  mockChecklistData,
} from './mockData'

function ok<T>(data: T): ApiResponse<T> {
  return { success: true, data }
}

export const mockApi = {
  chat: {
    sendMessage: vi.fn().mockResolvedValue({ data: ok<ChatMessage>(mockChatMessage) }),
    getSessions: vi.fn().mockResolvedValue({ data: ok<ChatSession[]>([mockChatSession]) }),
    getSession: vi.fn().mockResolvedValue({ data: ok<ChatSession>(mockChatSession) }),
    createSession: vi.fn().mockResolvedValue({ data: ok<ChatSession>(mockChatSession) }),
  },
  documents: {
    getChecklist: vi.fn().mockResolvedValue({ data: ok<DocumentItem[]>(mockDocumentItems) }),
    uploadDocument: vi.fn().mockResolvedValue({ data: ok<DocumentItem>({ ...mockDocumentItems[0], uploaded: true }) }),
    analyzeDocument: vi.fn().mockResolvedValue({ data: ok<DocumentItem>(mockDocumentItems[0]) }),
    markComplete: vi.fn().mockResolvedValue({ data: ok<DocumentItem>({ ...mockDocumentItems[0], uploaded: true }) }),
  },
  application: {
    getApplications: vi.fn().mockResolvedValue({ data: ok<VisaApplication[]>([mockVisaApplication]) }),
    getApplication: vi.fn().mockResolvedValue({ data: ok<VisaApplication>(mockVisaApplication) }),
    createApplication: vi.fn().mockResolvedValue({ data: ok<VisaApplication>(mockVisaApplication) }),
    updateStatus: vi.fn().mockResolvedValue({ data: ok<VisaApplication>({ ...mockVisaApplication, status: 'submitted' }) }),
  },
  visa: {
    getCountries: vi.fn().mockResolvedValue({ data: ok<VisaCountry[]>(mockVisaCountries) }),
    getVisaTypes: vi.fn().mockResolvedValue({ data: ok<VisaType[]>(mockVisaTypes) }),
    getRequirements: vi.fn().mockResolvedValue({ data: ok<VisaRequirement[]>(mockVisaRequirements) }),
  },
  checklist: {
    generate: vi.fn().mockResolvedValue({ data: ok<ChecklistData>(mockChecklistData) }),
  },
}

vi.mock('../../services/api', () => ({
  default: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
  chatApi: mockApi.chat,
  documentsApi: mockApi.documents,
  applicationApi: mockApi.application,
  visaApi: mockApi.visa,
  checklistApi: mockApi.checklist,
}))
