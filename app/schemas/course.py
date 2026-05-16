from typing import Optional

from pydantic import BaseModel


class CourseCreate(BaseModel):
    title: str
    description: Optional[str] = None
    department: str


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    department: Optional[str] = None


class CourseOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    department: str
    teacher_id: int

    model_config = {"from_attributes": True}


class EnrollmentOut(BaseModel):
    id: int
    student_id: int
    course_id: int

    model_config = {"from_attributes": True}
