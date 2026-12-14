from pydantic import BaseModel, Field
from typing import List


class FeasibilityItem(BaseModel):
    requirement: str
    status: str
    explanation: str
    dependencies: List[str] = Field(default_factory=list)


class FeasibilityReport(BaseModel):
    overall_status: str
    summary: str
    feasible_requirements: List[FeasibilityItem] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    technical_dependencies: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    unanswered_questions: List[str] = Field(default_factory=list)
    knowledge_sources: List[dict] = Field(default_factory=list)