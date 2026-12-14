from app.models.scope import ScopeEstimate
from app.services.gemini_service import generate_json


def estimate_project_scope(
    meeting_analysis: dict,
    feasibility_report: dict | None = None
) -> ScopeEstimate:

    requirements = meeting_analysis.get("requirements", [])

    if not requirements:
        raise ValueError("No requirements available for scope estimation")

    prompt = f"""
You are a senior technical project manager and solution architect.

Prepare a realistic initial project scope and effort estimate.

PROJECT INFORMATION:
Project: {meeting_analysis.get('project_name', 'Unnamed Project')}

Meeting Summary:
{meeting_analysis.get('meeting_summary', '')}

Business Goals:
{meeting_analysis.get('business_goals', [])}

Requirements:
{requirements}

Constraints:
{meeting_analysis.get('constraints', [])}

Assumptions:
{meeting_analysis.get('assumptions', [])}

Open Questions:
{meeting_analysis.get('open_questions', [])}

Feasibility Report:
{feasibility_report or 'Not available'}

INSTRUCTIONS:

1. Identify requirements that belong in the initial project scope.
2. Identify reasonable items that should remain out of scope.
3. Estimate implementation hours for each in-scope requirement.
4. Include development, testing and integration effort where relevant.
5. Account for dependencies between requirements.
6. Recommend an appropriate project team.
7. Identify delivery risks and estimation assumptions.
8. Calculate total estimated hours from individual requirement estimates.
9. Estimate timeline in weeks, considering parallel work where reasonable.
10. Do not invent confirmed budgets, deadlines or client commitments.
11. Clearly identify uncertainty caused by unanswered questions.
12. If feasibility evidence is insufficient, highlight the need for technical review.

Return valid JSON matching this exact structure:

{{
    "project_name": "string",
    "scope_summary": "string",
    "in_scope": [
        {{
            "title": "string",
            "description": "string",
            "priority": "high | medium | low",
            "requirement_type": "functional | non-functional",
            "estimated_hours": 0,
            "dependencies": []
        }}
    ],
    "out_of_scope": [],
    "assumptions": [],
    "estimated_total_hours": 0,
    "estimated_timeline_weeks": 0,
    "team_recommendation": [],
    "risks": [],
    "estimation_notes": []
}}

Return JSON only. All estimates must be non-negative.
"""

    result = generate_json(prompt)

    scope = ScopeEstimate.model_validate(result)

    # Calculate total from individual estimates to avoid inconsistent totals.
    calculated_total = sum(
        item.estimated_hours for item in scope.in_scope
    )

    scope.estimated_total_hours = calculated_total

    return scope