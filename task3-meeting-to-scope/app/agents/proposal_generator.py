from app.models.proposal import Proposal
from app.services.gemini_service import generate_json


def generate_project_proposal(
    meeting_analysis: dict,
    feasibility_report: dict,
    scope_estimate: dict
) -> Proposal:

    prompt = f"""
You are a senior business analyst and technical consultant.

Create a professional client-ready project proposal using
ONLY the information provided below.

MEETING ANALYSIS:
{meeting_analysis}

FEASIBILITY REPORT:
{feasibility_report}

PROJECT SCOPE AND ESTIMATE:
{scope_estimate}

RULES:
1. Clearly explain the proposed solution.
2. Include business objectives and project deliverables.
3. Separate included and excluded scope.
4. Include estimated hours and timeline from the scope estimate.
5. Include recommended team members or roles.
6. Mention assumptions, risks and dependencies.
7. Identify pending client decisions.
8. Provide practical next steps.
9. Never invent budgets, prices, deadlines or commitments.
10. If feasibility is uncertain, clearly communicate that.
11. Do not present estimates as guaranteed commitments.

Return valid JSON matching this structure:

{{
    "project_name": "string",
    "executive_summary": "string",
    "business_objectives": [],
    "proposed_solution": "string",
    "scope_included": [],
    "scope_excluded": [],
    "deliverables": [],
    "estimated_hours": 0,
    "estimated_timeline_weeks": 0,
    "recommended_team": [],
    "assumptions": [],
    "risks": [],
    "dependencies": [],
    "pending_client_decisions": [],
    "next_steps": []
}}

Return JSON only.
"""

    result = generate_json(prompt)

    proposal = Proposal.model_validate(result)

    # Preserve estimates calculated by the scope estimator.
    proposal.estimated_hours = float(
        scope_estimate.get("estimated_total_hours", 0)
    )

    proposal.estimated_timeline_weeks = float(
        scope_estimate.get("estimated_timeline_weeks", 0)
    )

    return proposal