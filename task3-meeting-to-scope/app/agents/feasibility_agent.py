from app.models.feasibility import FeasibilityReport
from app.services.knowledge_brain_service import query_knowledge_brain
from app.services.gemini_service import generate_json


def assess_feasibility(meeting_analysis: dict) -> FeasibilityReport:
    requirements = meeting_analysis.get("requirements", [])

    if not requirements:
        raise ValueError("No requirements available for feasibility analysis")

    requirement_text = "\n".join(
        f"- {item.get('title')}: {item.get('description')}"
        for item in requirements
    )

    question = f"""
Identify relevant technical documentation, capabilities,
limitations and implementation guidance for this project.

Project: {meeting_analysis.get('project_name')}

Requirements:
{requirement_text}
"""

    knowledge = query_knowledge_brain(question)

    if knowledge.get("status") != "answered":
        return FeasibilityReport(
            overall_status="needs_review",
            summary=(
                "Feasibility could not be fully assessed because "
                "the Knowledge Brain did not provide sufficient evidence."
            ),
            feasible_requirements=[
                {
                    "requirement": item.get("title", "Unnamed requirement"),
                    "status": "unknown",
                    "explanation": "Insufficient technical evidence.",
                    "dependencies": []
                }
                for item in requirements
            ],
            unanswered_questions=[
                "Technical feasibility requires further investigation."
            ],
            knowledge_sources=knowledge.get("sources", [])
        )

    prompt = f"""
You are a senior technical architect.

Assess technical feasibility using ONLY the meeting requirements
and the supplied Knowledge Brain evidence.

Do not invent technical capabilities.

PROJECT:
{meeting_analysis.get('project_name')}

REQUIREMENTS:
{requirement_text}

KNOWLEDGE BRAIN EVIDENCE:
{knowledge.get('answer', '')}

Return valid JSON:

{{
  "overall_status": "feasible | partially_feasible | not_feasible | needs_review",
  "summary": "string",
  "feasible_requirements": [
    {{
      "requirement": "string",
      "status": "feasible | partially_feasible | not_feasible | unknown",
      "explanation": "string",
      "dependencies": []
    }}
  ],
  "risks": [],
  "technical_dependencies": [],
  "recommendations": [],
  "unanswered_questions": []
}}

Use unknown when evidence is insufficient.
Do not confuse missing evidence with technical impossibility.
"""

    try:
        result = generate_json(prompt)
        result["knowledge_sources"] = knowledge.get("sources", [])
        return FeasibilityReport.model_validate(result)

    except Exception:
        return FeasibilityReport(
            overall_status="needs_review",
            summary=(
                "Meeting analysis and Knowledge Brain retrieval succeeded, "
                "but the AI feasibility assessment could not be completed. "
                "Please retry when the AI provider is available."
            ),
            feasible_requirements=[
                {
                    "requirement": item.get("title", "Unnamed requirement"),
                    "status": "unknown",
                    "explanation": (
                        "Automated feasibility assessment was interrupted. "
                        "Manual technical review is required."
                    ),
                    "dependencies": []
                }
                for item in requirements
            ],
            risks=["Automated feasibility assessment was interrupted."],
            unanswered_questions=[
                "A technical architect must verify feasibility."
            ],
            knowledge_sources=knowledge.get("sources", [])
        )