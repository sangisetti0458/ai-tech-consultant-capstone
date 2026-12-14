from app.models.change_tracking import ScopeChangeReport
from app.services.gemini_service import generate_json


def track_scope_changes(
    original_scope: dict,
    follow_up_transcript: str
) -> ScopeChangeReport:

    if not follow_up_transcript or len(follow_up_transcript.strip()) < 30:
        raise ValueError("Follow-up transcript must contain at least 30 characters")

    original_requirements = original_scope.get("in_scope", [])

    if not original_requirements:
        raise ValueError("Original scope has no in-scope requirements")

    prompt = f"""
You are a senior business analyst and project manager.

Compare the original approved project scope against the client's
follow-up meeting transcript.

ORIGINAL APPROVED SCOPE:
{original_scope}

FOLLOW-UP CLIENT TRANSCRIPT:
{follow_up_transcript}

Identify:

1. Added requirements: requested now but absent from original scope.
2. Modified requirements: existing requirements whose requested behavior
   or acceptance expectations have changed.
3. Removed requirements: original requirements the client explicitly
   wants removed.
4. Additional effort in hours caused by the changes.
5. Revised total estimated project hours.
6. Additional timeline in weeks.
7. Risks and dependencies.
8. Recommendations and approvals needed.

IMPORTANT:
- Do not classify an unchanged requirement as a change.
- Do not treat questions or discussions as confirmed requirements.
- Do not invent client commitments.
- Do not assume a requirement is removed unless explicitly stated.
- Do not count the same change twice.
- Keep estimates non-negative.
- Original estimated hours: {original_scope.get('estimated_total_hours', 0)}
- Revised total must equal original hours plus additional hours.
- If there are no confirmed changes, return empty change lists.
- Client approval must remain required.

Return JSON only, matching this structure:

{{
  "project_name": "string",
  "change_summary": "string",
  "added_requirements": [
    {{
      "requirement": "string",
      "description": "string",
      "reason": "string"
    }}
  ],
  "modified_requirements": [
    {{
      "requirement": "string",
      "description": "string",
      "reason": "string"
    }}
  ],
  "removed_requirements": [
    {{
      "requirement": "string",
      "description": "string",
      "reason": "string"
    }}
  ],
  "additional_estimated_hours": 0,
  "revised_total_hours": 0,
  "additional_timeline_weeks": 0,
  "risks": [],
  "recommendations": [],
  "requires_client_approval": true
}}
"""

    result = generate_json(prompt)

    original_hours = float(
        original_scope.get("estimated_total_hours", 0)
    )

    additional_hours = float(
        result.get("additional_estimated_hours", 0)
    )

    if additional_hours < 0:
        raise ValueError("Additional estimated hours cannot be negative")

    # Calculate the revised total ourselves instead of trusting
    # an inconsistent model-generated total.
    result["revised_total_hours"] = original_hours + additional_hours

    # Scope changes always require human/client approval.
    result["requires_client_approval"] = True

    return ScopeChangeReport.model_validate(result)