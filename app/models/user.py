from sqlalchemy import Boolean, Column, Enum, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class User(Base):
    """
    User model.
    role = 'student' | 'teacher'
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum("student", "teacher", name="user_role"), default="student", nullable=False)
    is_active = Column(Boolean, default=True)

    # Relationships
    courses = relationship("Course", back_populates="teacher")           # teacher's courses
    enrollments = relationship("Enrollment", back_populates="student")   # student's enrollments
    submissions = relationship("Submission", back_populates="student")   # student's submissions
