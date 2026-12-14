from typing import List
from pydantic import BaseModel, Field


class Proposal(BaseModel):
    project_name: str
    executive_summary: str
    business_objectives: List[str] = Field(default_factory=list)
    proposed_solution: str
    scope_included: List[str] = Field(default_factory=list)
    scope_excluded: List[str] = Field(default_factory=list)
    deliverables: List[str] = Field(default_factory=list)
    estimated_hours: float = Field(default=0, ge=0)
    estimated_timeline_weeks: float = Field(default=0, ge=0)
    recommended_team: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)
    pending_client_decisions: List[str] = Field(default_factory=list)
    next_steps: List[str] = Field(default_factory=list)