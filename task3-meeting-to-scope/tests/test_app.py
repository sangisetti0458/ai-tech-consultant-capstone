import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.meeting import MeetingAnalysis
from app.models.feasibility import FeasibilityReport
from app.models.scope import ScopeEstimate
from app.models.proposal import Proposal

client = TestClient(app)

TRANSCRIPT = """
Client: We need an online grocery website.
Customers should register, browse products, add items to a cart,
and pay online. We also need an admin dashboard.
The project should be completed within three months.
"""

def sample_analysis():
    return MeetingAnalysis(
        project_name="Online Grocery Website",
        meeting_summary="Build an online grocery platform.",
        business_goals=["Launch an online grocery business"],
        stakeholders=[
            {"name": "Client", "role": "Project Owner"}
        ],
        requirements=[
            {
                "title": "User Registration",
                "description": "Customers can register.",
                "priority": "high",
                "requirement_type": "functional"
            },
            {
                "title": "Online Payments",
                "description": "Customers can pay online.",
                "priority": "high",
                "requirement_type": "functional"
            }
        ],
        constraints=["Three-month timeline"],
        assumptions=[],
        open_questions=["What is the project budget?"],
        risks=["Budget is not finalized"]
    )


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_meeting_success(monkeypatch):
    monkeypatch.setattr(
        "app.main.analyze_meeting",
        lambda transcript: sample_analysis()
    )

    response = client.post(
        "/api/meetings/analyze",
        json={"transcript": TRANSCRIPT}
    )

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["project_name"] == "Online Grocery Website"
    assert len(data["requirements"]) == 2


def test_analyze_meeting_rejects_short_transcript():
    response = client.post(
        "/api/meetings/analyze",
        json={"transcript": "Too short"}
    )

    assert response.status_code == 422


def test_analyze_meeting_handles_provider_error(monkeypatch):
    def raise_error(transcript):
        raise RuntimeError("Provider unavailable")

    monkeypatch.setattr(
        "app.main.analyze_meeting",
        raise_error
    )

    response = client.post(
        "/api/meetings/analyze",
        json={"transcript": TRANSCRIPT}
    )

    assert response.status_code == 502


def test_feasibility_insufficient_evidence(monkeypatch):
    monkeypatch.setattr(
        "app.main.analyze_meeting",
        lambda transcript: sample_analysis()
    )

    monkeypatch.setattr(
        "app.agents.feasibility_agent.query_knowledge_brain",
        lambda question: {
            "status": "insufficient_evidence",
            "answer": "",
            "sources": []
        }
    )

    response = client.post(
        "/api/meetings/feasibility",
        json={"transcript": TRANSCRIPT}
    )

    assert response.status_code == 200

    report = response.json()["feasibility_report"]
    assert report["overall_status"] == "needs_review"
    assert len(report["unanswered_questions"]) > 0


def test_feasibility_success_with_evidence(monkeypatch):
    monkeypatch.setattr(
        "app.main.analyze_meeting",
        lambda transcript: sample_analysis()
    )

    monkeypatch.setattr(
        "app.agents.feasibility_agent.query_knowledge_brain",
        lambda question: {
            "status": "answered",
            "answer": "The documentation supports the requested features.",
            "sources": [{"title": "Payment Documentation"}]
        }
    )

    monkeypatch.setattr(
        "app.agents.feasibility_agent.generate_json",
        lambda prompt: {
            "overall_status": "partially_feasible",
            "summary": "Some requirements need further review.",
            "feasible_requirements": [
                {
                    "requirement": "User Registration",
                    "status": "feasible",
                    "explanation": "Supported by the available evidence.",
                    "dependencies": []
                }
            ],
            "risks": [],
            "technical_dependencies": [],
            "recommendations": ["Confirm payment integration details."],
            "unanswered_questions": []
        }
    )

    response = client.post(
        "/api/meetings/feasibility",
        json={"transcript": TRANSCRIPT}
    )

    assert response.status_code == 200

    report = response.json()["feasibility_report"]
    assert report["overall_status"] == "partially_feasible"
    assert len(report["knowledge_sources"]) == 1


def test_feasibility_handles_analysis_error(monkeypatch):
    def raise_error(transcript):
        raise RuntimeError("Analysis failed")

    monkeypatch.setattr(
        "app.main.analyze_meeting",
        raise_error
    )

    response = client.post(
        "/api/meetings/feasibility",
        json={"transcript": TRANSCRIPT}
    )

    assert response.status_code == 502

def test_generate_project_scope_success(monkeypatch):
    monkeypatch.setattr(
        "app.main.analyze_meeting",
        lambda transcript: sample_analysis()
    )

    monkeypatch.setattr(
        "app.main.assess_feasibility",
        lambda analysis: FeasibilityReport(
            overall_status="feasible",
            summary="Requirements are technically feasible.",
            feasible_requirements=[],
            risks=[],
            technical_dependencies=[],
            recommendations=[],
            unanswered_questions=[],
            knowledge_sources=[]
        )
    )

    monkeypatch.setattr(
        "app.main.estimate_project_scope",
        lambda analysis, feasibility: ScopeEstimate(
            project_name="Online Grocery Website",
            scope_summary="Initial grocery platform development.",
            in_scope=[
                {
                    "title": "User Registration",
                    "description": "Customer registration.",
                    "priority": "high",
                    "requirement_type": "functional",
                    "estimated_hours": 20,
                    "dependencies": []
                },
                {
                    "title": "Online Payments",
                    "description": "Payment gateway integration.",
                    "priority": "high",
                    "requirement_type": "functional",
                    "estimated_hours": 30,
                    "dependencies": ["User Registration"]
                }
            ],
            out_of_scope=["Mobile application"],
            assumptions=["Payment provider will supply API access."],
            estimated_total_hours=50,
            estimated_timeline_weeks=4,
            team_recommendation=["Backend Developer", "Frontend Developer"],
            risks=["Payment integration delays"],
            estimation_notes=["Initial estimates require client validation."]
        )
    )

    response = client.post(
        "/api/meetings/scope",
        json={"transcript": TRANSCRIPT}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["meeting_analysis"]["project_name"] == "Online Grocery Website"
    assert data["feasibility_report"]["overall_status"] == "feasible"
    assert len(data["scope_estimate"]["in_scope"]) == 2
    assert data["scope_estimate"]["estimated_total_hours"] == 50


def test_generate_project_scope_handles_analysis_error(monkeypatch):
    def raise_error(transcript):
        raise RuntimeError("Analysis failed")

    monkeypatch.setattr(
        "app.main.analyze_meeting",
        raise_error
    )

    response = client.post(
        "/api/meetings/scope",
        json={"transcript": TRANSCRIPT}
    )

    assert response.status_code == 502    


from app.models.change_tracking import ScopeChangeReport


def sample_scope():
    return ScopeEstimate(
        project_name="Online Grocery Website",
        scope_summary="Initial grocery platform.",
        in_scope=[
            {
                "title": "User Registration",
                "description": "Customers can register.",
                "priority": "high",
                "requirement_type": "functional",
                "estimated_hours": 20,
                "dependencies": []
            }
        ],
        out_of_scope=["Mobile application"],
        assumptions=[],
        estimated_total_hours=20,
        estimated_timeline_weeks=4,
        team_recommendation=["Developer"],
        risks=[],
        estimation_notes=[]
    )


def test_track_scope_changes_success(monkeypatch):
    def fake_tracker(original_scope, follow_up_transcript):
        return ScopeChangeReport(
            project_name="Online Grocery Website",
            change_summary="Client requested a delivery tracking feature.",
            added_requirements=[
                {
                    "requirement": "Delivery Tracking",
                    "description": "Customers can track deliveries.",
                    "reason": "New client request."
                }
            ],
            modified_requirements=[],
            removed_requirements=[],
            additional_estimated_hours=15,
            revised_total_hours=35,
            additional_timeline_weeks=1,
            risks=["Additional integration complexity"],
            recommendations=["Obtain client approval."],
            requires_client_approval=True
        )

    monkeypatch.setattr(
        "app.main.track_scope_changes",
        fake_tracker
    )

    response = client.post(
        "/api/meetings/track-changes",
        json={
            "original_scope": sample_scope().model_dump(),
            "follow_up_transcript": (
                "Client: We also need delivery tracking "
                "so customers can monitor their orders."
            )
        }
    )

    assert response.status_code == 200

    report = response.json()["change_report"]

    assert report["additional_estimated_hours"] == 15
    assert report["revised_total_hours"] == 35
    assert len(report["added_requirements"]) == 1
    assert report["requires_client_approval"] is True


def test_track_scope_changes_rejects_short_transcript():
    response = client.post(
        "/api/meetings/track-changes",
        json={
            "original_scope": sample_scope().model_dump(),
            "follow_up_transcript": "Too short"
        }
    )

    assert response.status_code == 422


def test_track_scope_changes_handles_provider_error(monkeypatch):
    def raise_error(original_scope, follow_up_transcript):
        raise RuntimeError("Provider unavailable")

    monkeypatch.setattr(
        "app.main.track_scope_changes",
        raise_error
    )

    response = client.post(
        "/api/meetings/track-changes",
        json={
            "original_scope": sample_scope().model_dump(),
            "follow_up_transcript": (
                "Client: We need to add delivery tracking "
                "to the existing grocery application."
            )
        }
    )

    assert response.status_code == 503


def test_generate_proposal_success(monkeypatch):
    sample_proposal = Proposal(
        project_name="Online Grocery Website",
        executive_summary="Build an online grocery platform.",
        business_objectives=["Launch an online grocery business"],
        proposed_solution="Develop a web-based grocery platform.",
        scope_included=["User registration", "Online payments"],
        scope_excluded=["Mobile application"],
        deliverables=["Working website", "Admin dashboard"],
        estimated_hours=120,
        estimated_timeline_weeks=12,
        recommended_team=["Developer", "Tester"],
        assumptions=["Payment provider will be supplied"],
        risks=["Payment integration delays"],
        dependencies=["Payment gateway"],
        pending_client_decisions=["Select payment provider"],
        next_steps=["Approve project scope"]
    )

    monkeypatch.setattr(
        "app.main.generate_project_proposal",
        lambda meeting, feasibility, scope: sample_proposal
    )

    response = client.post(
        "/api/meetings/proposal",
        json={
            "meeting_analysis": sample_analysis().model_dump(),
            "feasibility_report": {
                "overall_status": "partially_feasible",
                "summary": "Some requirements need review."
            },
            "scope_estimate": sample_scope().model_dump()
        }
    )

    assert response.status_code == 200
    assert response.json()["proposal"]["project_name"] == "Online Grocery Website"


def test_generate_proposal_handles_provider_error(monkeypatch):
    def raise_error(meeting, feasibility, scope):
        raise RuntimeError("Provider unavailable")

    monkeypatch.setattr(
        "app.main.generate_project_proposal",
        raise_error
    )

    response = client.post(
        "/api/meetings/proposal",
        json={
            "meeting_analysis": sample_analysis().model_dump(),
            "feasibility_report": {
                "overall_status": "feasible",
                "summary": "Requirements are feasible."
            },
            "scope_estimate": sample_scope().model_dump()
        }
    )

    assert response.status_code == 503    