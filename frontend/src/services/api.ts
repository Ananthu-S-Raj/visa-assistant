import axios from 'axios'
import type {
  ApiResponse,
  AuthResponse,
  ChatMessage,
  ChatSession,
  ChecklistRequest,
  ChecklistResponse,
  DocumentItem,
  VisaApplication,
  VisaCountry,
  VisaType,
  VisaRequirement,
} from '../types'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// Attach JWT token if present
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const status = err.response?.status
    const detail = err.response?.data?.detail
    const message = detail ?? err.message ?? 'An unexpected error occurred'

    if (status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
    if (status === 404) throw new Error(message)
    if (status === 422) throw new Error(`Validation error: ${message}`)
    if (status === 502) throw new Error('External service unavailable. Please try again later.')
    if (status === 500) throw new Error('Server error. Please try again later.')
    if (!err.response) throw new Error('Network error. Please check your connection.')

    throw new Error(message)
  },
)

// ---------------------------------------------------------------------------
// Auth
// ---------------------------------------------------------------------------

export const authApi = {
  register: (email: string, password: string, fullName: string) =>
    api.post<ApiResponse<AuthResponse>>('/auth/register', {
      email,
      password,
      full_name: fullName,
    }),

  login: (email: string, password: string) =>
    api.post<ApiResponse<AuthResponse>>('/auth/login', { email, password }),

  getMe: () =>
    api.get<ApiResponse<{ user: { id: string; email: string; full_name: string } }>>('/auth/me'),
}

// ---------------------------------------------------------------------------
// Chat
// ---------------------------------------------------------------------------

export const chatApi = {
  sendMessage: (sessionId: string, content: string) =>
    api.post<ApiResponse<ChatMessage>>('/chat', { session_id: sessionId, content }),

  getSessions: () =>
    api.get<ApiResponse<ChatSession[]>>('/chat/sessions'),

  getSession: (id: string) =>
    api.get<ApiResponse<ChatSession>>(`/chat/sessions/${id}`),

  createSession: () =>
    api.post<ApiResponse<ChatSession>>('/chat/sessions'),
}

// ---------------------------------------------------------------------------
// Documents
// ---------------------------------------------------------------------------

export const documentsApi = {
  getChecklist: (visaType?: string) =>
    api.get<ApiResponse<DocumentItem[]>>('/documents/checklist', {
      params: { visaType },
    }),

  uploadDocument: (file: File, documentId: string) => {
    const form = new FormData()
    form.append('file', file)
    return api.post<ApiResponse<DocumentItem>>(
      `/documents/upload?document_id=${encodeURIComponent(documentId)}`,
      form,
      { headers: { 'Content-Type': 'multipart/form-data' } },
    )
  },

  analyzeDocument: (documentType: string, fileName: string, content?: string) =>
    api.post<ApiResponse<DocumentItem>>('/documents/analyze', {
      document_type: documentType,
      file_name: fileName,
      content,
    }),

  markComplete: (documentId: string) =>
    api.patch<ApiResponse<DocumentItem>>(`/documents/${documentId}/complete`),
}

// ---------------------------------------------------------------------------
// Application Tracker
// ---------------------------------------------------------------------------

export const applicationApi = {
  getApplications: () =>
    api.get<ApiResponse<VisaApplication[]>>('/applications'),

  getApplication: (id: string) =>
    api.get<ApiResponse<VisaApplication>>(`/applications/${id}`),

  createApplication: (country: string, visaType: string) =>
    api.post<ApiResponse<VisaApplication>>('/applications', {
      country,
      visa_type: visaType,
    }),

  updateStatus: (id: string, status: string) =>
    api.patch<ApiResponse<VisaApplication>>(`/applications/${id}/status`, {
      status,
    }),
}

// ---------------------------------------------------------------------------
// Visa Search
// ---------------------------------------------------------------------------

export const visaApi = {
  getCountries: () =>
    api.get<ApiResponse<VisaCountry[]>>('/visa/countries'),

  getVisaTypes: (countryCode: string) =>
    api.get<ApiResponse<VisaType[]>>(`/visa/countries/${countryCode}/types`),

  getRequirements: (countryCode: string, visaTypeId: string) =>
    api.get<ApiResponse<VisaRequirement[]>>(
      `/visa/countries/${countryCode}/types/${visaTypeId}/requirements`,
    ),
}

// ---------------------------------------------------------------------------
// Checklist Generator
// ---------------------------------------------------------------------------

export const checklistApi = {
  generate: (request: ChecklistRequest) =>
    api.post<ApiResponse<ChecklistResponse['data']>>('/generate-checklist', request),
}

export default api
