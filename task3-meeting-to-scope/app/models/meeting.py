from pydantic import BaseModel, Field
from typing import List


class Stakeholder(BaseModel):
    name: str
    role: str = "Not specified"


class Requirement(BaseModel):
    title: str
    description: str
    priority: str = "medium"
    requirement_type: str = "functional"


class MeetingAnalysis(BaseModel):
    project_name: str = "Unnamed Project"
    meeting_summary: str
    business_goals: List[str] = Field(default_factory=list)
    stakeholders: List[Stakeholder] = Field(default_factory=list)
    requirements: List[Requirement] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    open_questions: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)