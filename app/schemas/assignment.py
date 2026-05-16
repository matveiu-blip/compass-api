from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class AssignmentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    deadline: datetime
    max_score: int = 100
    course_id: int


class AssignmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    max_score: Optional[int] = None


class AssignmentOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    deadline: datetime
    max_score: int
    course_id: int

    model_config = {"from_attributes": True}


class SubmissionCreate(BaseModel):
    content: str
    assignment_id: int


class SubmissionGrade(BaseModel):
    """Teacher grades a submission."""
    score: int
    comment: Optional[str] = None


class SubmissionOut(BaseModel):
    id: int
    content: Optional[str]
    score: Optional[int]
    comment: Optional[str]
    submitted_at: datetime
    student_id: int
    assignment_id: int

    model_config = {"from_attributes": True}
