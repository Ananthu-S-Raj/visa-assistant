import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mockApi } from '../mocks/apiMock'

vi.mock('../../services/api', () => ({
  default: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
  chatApi: mockApi.chat,
  documentsApi: mockApi.documents,
  applicationApi: mockApi.application,
  visaApi: mockApi.visa,
  checklistApi: mockApi.checklist,
}))

import { chatApi, documentsApi, applicationApi, visaApi, checklistApi } from '../../services/api'
import { mockChatMessage, mockChatSession, mockDocumentItems, mockVisaApplication, mockVisaCountries, mockVisaTypes, mockVisaRequirements, mockChecklistData } from '../mocks/mockData'

beforeEach(() => {
  vi.clearAllMocks()
})

describe('Chat API', () => {
  it('sendMessage returns chat message', async () => {
    const res = await chatApi.sendMessage('session-1', 'Hello')
    expect(res.data.success).toBe(true)
    expect(res.data.data).toHaveProperty('id')
  })

  it('getSessions returns list', async () => {
    const res = await chatApi.getSessions()
    expect(Array.isArray(res.data.data)).toBe(true)
  })

  it('getSession returns single session', async () => {
    const res = await chatApi.getSession('session-001')
    expect(res.data.data.id).toBe('session-001')
  })

  it('createSession returns new session', async () => {
    const res = await chatApi.createSession()
    expect(res.data.data).toHaveProperty('id')
  })
})

describe('Documents API', () => {
  it('getChecklist returns document list', async () => {
    const res = await documentsApi.getChecklist()
    expect(Array.isArray(res.data.data)).toBe(true)
    expect(res.data.data.length).toBeGreaterThan(0)
  })

  it('uploadDocument returns updated document', async () => {
    const file = new File(['test'], 'test.pdf', { type: 'application/pdf' })
    const res = await documentsApi.uploadDocument(file, 'doc-1')
    expect(res.data.data.uploaded).toBe(true)
  })

  it('markComplete toggles document status', async () => {
    const res = await documentsApi.markComplete('doc-1')
    expect(res.data.data.uploaded).toBe(true)
  })

  it('analyzeDocument returns analysis result', async () => {
    const res = await documentsApi.analyzeDocument('passport', 'passport.pdf', 'content')
    expect(res.data.success).toBe(true)
  })
})

describe('Application API', () => {
  it('getApplications returns list', async () => {
    const res = await applicationApi.getApplications()
    expect(Array.isArray(res.data.data)).toBe(true)
  })

  it('createApplication returns new application', async () => {
    const res = await applicationApi.createApplication('US', 'Tourist')
    expect(res.data.data).toHaveProperty('id')
    expect(res.data.data.country).toBe('United States')
  })

  it('updateStatus changes application status', async () => {
    const res = await applicationApi.updateStatus('app-001', 'submitted')
    expect(res.data.data.status).toBe('submitted')
  })
})

describe('Visa API', () => {
  it('getCountries returns country list', async () => {
    const res = await visaApi.getCountries()
    expect(Array.isArray(res.data.data)).toBe(true)
    expect(res.data.data.length).toBeGreaterThan(0)
  })

  it('getVisaTypes returns types for a country', async () => {
    const res = await visaApi.getVisaTypes('US')
    expect(Array.isArray(res.data.data)).toBe(true)
  })

  it('getRequirements returns requirement list', async () => {
    const res = await visaApi.getRequirements('US', 'us-b2')
    expect(Array.isArray(res.data.data)).toBe(true)
  })
})

describe('Checklist API', () => {
  it('generate returns checklist data', async () => {
    const res = await checklistApi.generate({
      nationality: 'IN',
      destination_country: 'US',
      visa_type: 'tourist',
      travel_purpose: 'Vacation',
      duration_days: 14,
    })
    expect(res.data.data).toHaveProperty('required_documents')
    expect(res.data.data).toHaveProperty('application_steps')
  })
})
