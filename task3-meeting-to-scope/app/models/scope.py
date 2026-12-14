from typing import List
from pydantic import BaseModel, Field


class ScopeItem(BaseModel):
    title: str
    description: str
    priority: str = "medium"
    requirement_type: str = "functional"
    estimated_hours: float = Field(default=0, ge=0)
    dependencies: List[str] = Field(default_factory=list)


class ScopeEstimate(BaseModel):
    project_name: str
    scope_summary: str
    in_scope: List[ScopeItem] = Field(default_factory=list)
    out_of_scope: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    estimated_total_hours: float = Field(default=0, ge=0)
    estimated_timeline_weeks: float = Field(default=0, ge=0)
    team_recommendation: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    estimation_notes: List[str] = Field(default_factory=list)