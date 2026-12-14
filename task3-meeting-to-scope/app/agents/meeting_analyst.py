from app.models.meeting import MeetingAnalysis
from app.services.gemini_service import generate_json


def analyze_meeting(transcript: str) -> MeetingAnalysis:
    if not transcript or len(transcript.strip()) < 30:
        raise ValueError("Meeting transcript must contain at least 30 characters")

    prompt = f"""
You are an expert business analyst.

Analyze the following client meeting transcript.

Extract:
1. Project name
2. Meeting summary
3. Business goals
4. Stakeholders and their roles
5. Functional and non-functional requirements
6. Requirement priorities: high, medium, or low
7. Constraints
8. Assumptions
9. Open questions
10. Project risks

Important rules:
- Only use information supported by the transcript.
- Do not invent requirements, stakeholders, dates, budgets, or commitments.
- If information is missing, identify it as an open question.
- Clearly distinguish assumptions from confirmed requirements.
- Return valid JSON matching this structure:

{{
  "project_name": "string",
  "meeting_summary": "string",
  "business_goals": [],
  "stakeholders": [
    {{"name": "string", "role": "string"}}
  ],
  "requirements": [
    {{
      "title": "string",
      "description": "string",
      "priority": "high | medium | low",
      "requirement_type": "functional | non-functional"
    }}
  ],
  "constraints": [],
  "assumptions": [],
  "open_questions": [],
  "risks": []
}}

MEETING TRANSCRIPT:
{transcript}
"""

    result = generate_json(prompt)

    return MeetingAnalysis.model_validate(result)