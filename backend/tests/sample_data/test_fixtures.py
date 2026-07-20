"""JSON test fixtures for ingestion pipeline tests."""

SAMPLE_DOCUMENTS = {
    "visa_requirements.txt": """US Tourist Visa Requirements

To apply for a B-2 tourist visa to the United States, you will need:

1. Valid Passport - Must be valid for at least 6 months beyond your planned stay.
2. DS-160 Confirmation Page - Complete the online nonimmigrant visa application.
3. Passport-size Photo - Recent photo meeting US visa photo requirements.
4. Financial Evidence - Bank statements, tax returns, or employment verification.
5. Travel Itinerary - Proof of planned travel dates and accommodations.
6. Proof of Ties - Evidence of ties to your home country (property, family, job).

Processing Time: 2-4 weeks
Fee: $185
Interview: Required at US Embassy/Consulate
""",
    "embassy_procedures.txt": """US Embassy Appointment Procedures

Steps to schedule your visa interview:

1. Complete the DS-160 form online at ceac.state.gov
2. Pay the visa application fee ($185 for B-2 visa)
3. Schedule an appointment at ustraveldocs.com
4. Gather all required documents
5. Attend your interview on the scheduled date
6. Wait for processing (typically 2-4 weeks)
7. Receive your passport with visa via courier

Important Notes:
- Arrive 15 minutes before your appointment
- Bring all original documents plus photocopies
- Dress professionally for the interview
- Answer all questions honestly and concisely
""",
    "application_guidelines.json": """{
    "sections": [
        {
            "title": "Application Tips",
            "content": "When applying for a US tourist visa, prepare thoroughly. Research the specific requirements for your nationality as they may vary."
        },
        {
            "title": "Interview Preparation",
            "content": "Practice common interview questions. Be ready to explain your travel purpose, how you will fund your trip, and your ties to your home country."
        },
        {
            "title": "Common Mistakes",
            "content": "Avoid these mistakes: providing incomplete documentation, lying on the application, not demonstrating sufficient financial means, and failing to show ties to home country."
        }
    ]
}""",
}

SAMPLE_CHECKLIST_REQUEST = {
    "nationality": "IN",
    "destination_country": "US",
    "visa_type": "tourist",
    "travel_purpose": "Vacation and sightseeing in New York and California",
    "duration_days": 14,
}

SAMPLE_CHAT_MESSAGES = [
    {"content": "What are the visa requirements for a US tourist visa?", "expected_tool": "visa_requirement_search"},
    {"content": "I need a document checklist for my trip to Canada", "expected_tool": "document_checklist"},
    {"content": "Can you analyze my passport?", "expected_tool": "document_analyzer"},
    {"content": "Create a new visa application for the UK", "expected_tool": "application_tracker"},
    {"content": "Check my application status", "expected_tool": "application_tracker"},
]

SAMPLE_COUNTRY_CODES = [
    ("US", "United States"),
    ("GB", "United Kingdom"),
    ("CA", "Canada"),
    ("DE", "Germany"),
    ("FR", "France"),
    ("AU", "Australia"),
    ("JP", "Japan"),
    ("IN", "India"),
]

SAMPLE_VISA_TYPES = [
    ("tourist", "Tourist / Visitor"),
    ("business", "Business"),
    ("student", "Student"),
    ("work", "Work / Employment"),
    ("transit", "Transit"),
    ("medical", "Medical"),
    ("family", "Family / Dependent"),
]

SAMPLE_DOCUMENT_TYPES = [
    "passport",
    "bank_statement",
    "invitation_letter",
    "employment_letter",
    "travel_insurance",
]

EMPTY_CONTENT_DOCUMENTS = {
    "passport": "",
    "bank_statement": "",
    "invitation_letter": "",
    "employment_letter": "",
    "travel_insurance": "",
}

WELL_FILLED_DOCUMENTS = {
    "passport": SAMPLE_DOCUMENTS["visa_requirements.txt"],
    "bank_statement": "Account Holder: John Doe\nBank: National Bank\nStatement Period: 01/06/2024\nEnding Balance: 7500.50",
    "invitation_letter": "Host Name: Jane Smith\nHost Address: 123 Main St\nPurpose of Visit: Family vacation\nDuration of Visit: 14 days\nHost Signature: Jane Smith 01/01/2025",
    "employment_letter": "Employee Name: John Doe\nJob Title: Engineer\nSalary: 75000\nLeave Approval: Approved for travel\nEmployer Contact: Acme Corp 555-0100",
    "travel_insurance": "Provider: Allianz\nCoverage Amount: 50000\nCoverage Dates: 15/01/2025\nPolicy Number: POL-2025-001",
}
