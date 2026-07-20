import type {
  ChatMessage,
  ChatSession,
  DocumentItem,
  VisaApplication,
  VisaCountry,
  VisaType,
  VisaRequirement,
  ChecklistData,
  TimelineEvent,
} from '../../types'

export const mockChatMessage: ChatMessage = {
  id: 'msg-001',
  role: 'assistant',
  content: 'You need a valid passport, DS-160 form, and a recent photo for a US tourist visa.',
  timestamp: '2025-01-15T10:30:00Z',
}

export const mockUserMessage: ChatMessage = {
  id: 'msg-002',
  role: 'user',
  content: 'What documents do I need for a US tourist visa?',
  timestamp: '2025-01-15T10:29:00Z',
}

export const mockChatSession: ChatSession = {
  id: 'session-001',
  title: 'US Visa Requirements',
  messages: [mockUserMessage, mockChatMessage],
  created_at: '2025-01-15T10:00:00Z',
}

export const mockDocumentItem: DocumentItem = {
  id: 'doc-001',
  name: 'Valid Passport',
  category: 'Identity Documents',
  required: true,
  uploaded: false,
}

export const mockUploadedDocument: DocumentItem = {
  id: 'doc-002',
  name: 'Travel Insurance',
  category: 'Insurance',
  required: true,
  uploaded: true,
  file_name: 'insurance.pdf',
  uploaded_at: '2025-01-15T12:00:00Z',
}

export const mockDocumentItems: DocumentItem[] = [
  { id: 'doc-1', name: 'Valid Passport', category: 'Identity Documents', required: true, uploaded: false },
  { id: 'doc-2', name: 'Passport Photos', category: 'Identity Documents', required: true, uploaded: true },
  { id: 'doc-3', name: 'DS-160 Form', category: 'Application Forms', required: true, uploaded: false },
  { id: 'doc-4', name: 'Bank Statements', category: 'Financial Documents', required: true, uploaded: false },
  { id: 'doc-5', name: 'Travel Insurance', category: 'Insurance', required: true, uploaded: true },
  { id: 'doc-6', name: 'Flight Booking', category: 'Travel Documents', required: false, uploaded: false },
]

export const mockVisaCountries: VisaCountry[] = [
  { code: 'US', name: 'United States', flag: '🇺🇸' },
  { code: 'GB', name: 'United Kingdom', flag: '🇬🇧' },
  { code: 'CA', name: 'Canada', flag: '🇨🇦' },
  { code: 'DE', name: 'Germany', flag: '🇩🇪' },
  { code: 'AU', name: 'Australia', flag: '🇦🇺' },
]

export const mockVisaTypes: VisaType[] = [
  { id: 'us-b1', name: 'B-1 Business Visitor', description: 'For business meetings.', processing_time: '2-4 weeks', fee: '$185' },
  { id: 'us-b2', name: 'B-2 Tourist Visitor', description: 'For tourism.', processing_time: '2-4 weeks', fee: '$185' },
  { id: 'us-f1', name: 'F-1 Student Visa', description: 'For full-time studies.', processing_time: '4-8 weeks', fee: '$185' },
]

export const mockVisaRequirements: VisaRequirement[] = [
  { category: 'Identity Documents', items: ['Valid passport (6+ months)', 'DS-160 confirmation', 'Photo'] },
  { category: 'Financial Documents', items: ['Bank statements', 'Employment letter'] },
  { category: 'Supporting Documents', items: ['Travel itinerary', 'Hotel reservations'] },
]

export const mockTimelineEvents: TimelineEvent[] = [
  { id: 'evt-1', status: 'not_started', title: 'Application Started', description: 'Process initiated.', date: '2025-01-15T10:00:00Z', completed: true },
  { id: 'evt-2', status: 'documents_gathering', title: 'Documents Gathering', description: 'Collecting documents.', date: '2025-01-15T10:00:00Z', completed: true },
  { id: 'evt-3', status: 'submitted', title: 'Application Submitted', description: 'Submitted to embassy.', date: '2025-01-20T10:00:00Z', completed: false },
  { id: 'evt-4', status: 'under_review', title: 'Under Review', description: 'Being reviewed.', date: '2025-01-25T10:00:00Z', completed: false },
]

export const mockVisaApplication: VisaApplication = {
  id: 'app-001',
  country: 'United States',
  visa_type: 'B-2 Tourist',
  status: 'documents_gathering',
  submitted_at: '2025-01-15T10:00:00Z',
  last_updated: '2025-01-15T10:00:00Z',
  timeline: mockTimelineEvents,
}

export const mockChecklistData: ChecklistData = {
  profile_summary: {
    nationality: 'India',
    nationality_code: 'IN',
    destination: 'United States',
    destination_code: 'US',
    visa_type: 'Tourist',
    visa_key: 'tourist',
    travel_purpose: 'Vacation',
    duration_days: 14,
    duration_label: '14 days',
    stay_category: 'short_stay',
  },
  required_documents: [
    { name: 'Valid Passport', description: '6+ months validity', category: 'Identity', status: 'required', tips: ['Check expiry'] },
    { name: 'DS-160 Confirmation', description: 'Online form', category: 'Application', status: 'required', tips: [] },
  ],
  optional_documents: [
    { name: 'Hotel Reservations', description: 'Proof of stay', category: 'Supporting', status: 'optional', tips: ['Book early'] },
  ],
  warnings: [
    { message: 'Passport must be valid for 6+ months', severity: 'warning', category: 'documents' },
  ],
  application_steps: [
    { order: 1, title: 'Complete DS-160', description: 'Fill online form', estimated_time: '30 min' },
    { order: 2, title: 'Schedule Interview', description: 'Book appointment', estimated_time: '1-2 weeks' },
  ],
  estimated_processing_time: '2-4 weeks',
  estimated_cost: '$185',
}
