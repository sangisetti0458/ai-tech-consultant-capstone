from typing import List
from pydantic import BaseModel, Field


class ScopeChangeItem(BaseModel):
    requirement: str
    description: str
    reason: str = ""


class ScopeChangeReport(BaseModel):
    project_name: str
    change_summary: str

    added_requirements: List[ScopeChangeItem] = Field(default_factory=list)
    modified_requirements: List[ScopeChangeItem] = Field(default_factory=list)
    removed_requirements: List[ScopeChangeItem] = Field(default_factory=list)

    additional_estimated_hours: float = Field(default=0, ge=0)
    revised_total_hours: float = Field(default=0, ge=0)
    additional_timeline_weeks: float = Field(default=0, ge=0)

    risks: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    requires_client_approval: bool = True