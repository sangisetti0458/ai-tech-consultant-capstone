from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agents.meeting_analyst import analyze_meeting
from app.agents.feasibility_agent import assess_feasibility
from app.agents.scope_estimator import estimate_project_scope

from app.models.scope import ScopeEstimate
from app.agents.change_tracker import track_scope_changes

from app.models.meeting import MeetingAnalysis
from app.models.feasibility import FeasibilityReport
from app.models.scope import ScopeEstimate
from app.agents.proposal_generator import generate_project_proposal

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Meeting-to-Scope API",
    description="AI-powered meeting analysis and project scoping",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TranscriptRequest(BaseModel):
    transcript: str = Field(min_length=30)

class ScopeChangeRequest(BaseModel):
    original_scope: ScopeEstimate
    follow_up_transcript: str = Field(min_length=30)    

class ProposalRequest(BaseModel):
    meeting_analysis: MeetingAnalysis
    feasibility_report: FeasibilityReport
    scope_estimate: ScopeEstimate    


@app.get("/")
def root():
    return {
        "message": "Meeting-to-Scope API is running",
        "status": "healthy"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/meetings/analyze")
def analyze_transcript(request: TranscriptRequest):
    try:
        analysis = analyze_meeting(request.transcript)

        return {
            "success": True,
            "data": analysis.model_dump()
        }

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Meeting analysis failed: {str(error)}"
        )

@app.post("/api/meetings/feasibility")
def evaluate_feasibility(request: TranscriptRequest):
    try:
        analysis = analyze_meeting(request.transcript)

    except Exception as error:
        error_message = str(error).upper()

        provider_unavailable = any(
            marker in error_message
            for marker in [
                "503",
                "UNAVAILABLE",
                "HIGH DEMAND",
                "OVERLOADED",
                "429",
                "RESOURCE_EXHAUSTED",
                "RATE LIMIT",
            ]
        )

        status_code = 503 if provider_unavailable else 502

        raise HTTPException(
            status_code=status_code,
            detail=f"Meeting analysis failed: {str(error)}"
        )

    try:
        report = assess_feasibility(analysis.model_dump())

        return {
            "success": True,
            "meeting_analysis": analysis.model_dump(),
            "feasibility_report": report.model_dump()
        }

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Feasibility assessment failed: {str(error)}"
        )

@app.post("/api/meetings/scope")
def generate_project_scope(request: TranscriptRequest):
    try:
        # Step 1: Analyze the meeting transcript
        analysis = analyze_meeting(request.transcript)

        # Step 2: Assess technical feasibility
        feasibility = assess_feasibility(analysis.model_dump())

        # Step 3: Estimate project scope and effort
        scope = estimate_project_scope(
            analysis.model_dump(),
            feasibility.model_dump()
        )

        return {
            "success": True,
            "meeting_analysis": analysis.model_dump(),
            "feasibility_report": feasibility.model_dump(),
            "scope_estimate": scope.model_dump()
        }

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    except Exception as error:
        error_message = str(error).upper()

        provider_unavailable = any(
            marker in error_message
            for marker in [
                "503",
                "UNAVAILABLE",
                "HIGH DEMAND",
                "OVERLOADED",
                "429",
                "RESOURCE_EXHAUSTED",
                "RATE LIMIT"
            ]
        )

        raise HTTPException(
            status_code=503 if provider_unavailable else 502,
            detail=f"Project scope generation failed: {str(error)}"
        )


@app.post("/api/meetings/track-changes")
def track_meeting_changes(request: ScopeChangeRequest):
    try:
        report = track_scope_changes(
            request.original_scope.model_dump(),
            request.follow_up_transcript
        )

        return {
            "success": True,
            "change_report": report.model_dump()
        }

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    except Exception as error:
        error_message = str(error).upper()

        provider_unavailable = any(
            marker in error_message
            for marker in [
                "503",
                "UNAVAILABLE",
                "HIGH DEMAND",
                "OVERLOADED",
                "429",
                "RESOURCE_EXHAUSTED",
                "RATE LIMIT"
            ]
        )

        raise HTTPException(
            status_code=503 if provider_unavailable else 502,
            detail=f"Scope change tracking failed: {str(error)}"
        )        


@app.post("/api/meetings/proposal")
def generate_proposal(request: ProposalRequest):
    try:
        proposal = generate_project_proposal(
            request.meeting_analysis.model_dump(),
            request.feasibility_report.model_dump(),
            request.scope_estimate.model_dump()
        )

        return {
            "success": True,
            "proposal": proposal.model_dump()
        }

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception as error:
        error_message = str(error).upper()

        provider_unavailable = any(
            marker in error_message
            for marker in [
                "503",
                "UNAVAILABLE",
                "HIGH DEMAND",
                "OVERLOADED",
                "429",
                "RESOURCE_EXHAUSTED",
                "RATE LIMIT"
            ]
        )

        raise HTTPException(
            status_code=503 if provider_unavailable else 502,
            detail=f"Proposal generation failed: {str(error)}"
        )        