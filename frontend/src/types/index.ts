export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
}

export interface ChatSession {
  id: string
  title: string
  messages: ChatMessage[]
  created_at: string
}

export interface DocumentItem {
  id: string
  name: string
  category: string
  required: boolean
  uploaded: boolean
  file_name?: string
  uploaded_at?: string
}

export interface ChecklistGroup {
  title: string
  items: DocumentItem[]
}

export interface VisaApplication {
  id: string
  country: string
  visa_type: string
  status: ApplicationStatus
  submitted_at: string
  last_updated: string
  timeline: TimelineEvent[]
}

export type ApplicationStatus =
  | 'not_started'
  | 'documents_gathering'
  | 'submitted'
  | 'under_review'
  | 'interview_scheduled'
  | 'decision'
  | 'approved'
  | 'rejected'

export interface TimelineEvent {
  id: string
  status: ApplicationStatus
  title: string
  description: string
  date: string
  completed: boolean
}

export interface VisaCountry {
  code: string
  name: string
  flag: string
}

export interface VisaType {
  id: string
  name: string
  description: string
  processing_time: string
  fee: string
}

export interface VisaRequirement {
  category: string
  items: string[]
}

export interface ApiResponse<T> {
  data: T
  message?: string
  success: boolean
}

// --- Checklist Generator Types ---

export interface ChecklistRequest {
  nationality: string
  destination_country: string
  visa_type: string
  travel_purpose: string
  duration_days: number
}

export type DocumentStatus = 'required' | 'optional' | 'conditional'

export type WarningSeverity = 'info' | 'warning' | 'critical'

export interface ChecklistDocument {
  name: string
  description: string
  category: string
  status: DocumentStatus
  tips: string[]
}

export interface ChecklistWarning {
  message: string
  severity: WarningSeverity
  category: string
}

export interface ChecklistApplicationStep {
  order: number
  title: string
  description: string
  estimated_time: string
}

export interface ChecklistProfileSummary {
  nationality: string
  nationality_code: string
  destination: string
  destination_code: string
  visa_type: string
  visa_key: string
  travel_purpose: string
  duration_days: number
  duration_label: string
  stay_category: string
}

export interface ChecklistData {
  profile_summary: ChecklistProfileSummary
  required_documents: ChecklistDocument[]
  optional_documents: ChecklistDocument[]
  warnings: ChecklistWarning[]
  application_steps: ChecklistApplicationStep[]
  estimated_processing_time: string
  estimated_cost: string
}

export interface ChecklistResponse {
  success: boolean
  data: ChecklistData
}

// --- Auth Types ---

export interface User {
  id: string
  email: string
  full_name: string
}

export interface AuthResponse {
  user: User
  token: string
}
