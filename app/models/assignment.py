from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class Assignment(Base):
    """Assignment (homework) created by a teacher for a course."""

    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    deadline = Column(DateTime, nullable=False)
    max_score = Column(Integer, default=100)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)

    # Relationships
    course = relationship("Course", back_populates="assignments")
    submissions = relationship("Submission", back_populates="assignment", cascade="all, delete-orphan")

    @property
    def days_left(self) -> int:
        delta = self.deadline - datetime.utcnow()
        return max(0, delta.days)


class Submission(Base):
    """Student's submission for an assignment."""

    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=True)           # text answer or file link
    score = Column(Integer, nullable=True)           # set by teacher after review
    comment = Column(Text, nullable=True)            # teacher's feedback
    submitted_at = Column(DateTime, default=datetime.utcnow)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=False)

    # Relationships
    student = relationship("User", back_populates="submissions")
    assignment = relationship("Assignment", back_populates="submissions")
