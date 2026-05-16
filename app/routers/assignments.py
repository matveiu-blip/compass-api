from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_teacher
from app.models.assignment import Assignment, Submission
from app.models.course import Course
from app.models.user import User
from app.schemas.assignment import (
    AssignmentCreate,
    AssignmentOut,
    AssignmentUpdate,
    SubmissionCreate,
    SubmissionGrade,
    SubmissionOut,
)

router = APIRouter(prefix="/assignments", tags=["Assignments"])


# ── ASSIGNMENTS ──────────────────────────────────────────────────────────────


@router.get("/", response_model=List[AssignmentOut])
def list_assignments(
    course_id: int = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get all assignments. Optionally filter by course_id."""
    query = db.query(Assignment)
    if course_id:
        query = query.filter(Assignment.course_id == course_id)
    return query.offset(skip).limit(limit).all()


@router.get("/my", response_model=List[AssignmentOut])
def my_assignments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Assignments for the current user:
    - **teacher** → assignments in their courses
    - **student** → assignments in courses they enrolled in
    """
    if current_user.role == "teacher":
        course_ids = [c.id for c in current_user.courses]
    else:
        course_ids = [e.course_id for e in current_user.enrollments]

    return (
        db.query(Assignment).filter(Assignment.course_id.in_(course_ids)).all()
    )


@router.get("/{assignment_id}", response_model=AssignmentOut)
def get_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get a specific assignment by ID."""
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return assignment


@router.post("/", response_model=AssignmentOut, status_code=status.HTTP_201_CREATED)
def create_assignment(
    data: AssignmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    """Create an assignment for a course. **Teacher only — must own the course.**"""
    course = db.query(Course).filter(Course.id == data.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your course")

    assignment = Assignment(**data.model_dump())
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.patch("/{assignment_id}", response_model=AssignmentOut)
def update_assignment(
    assignment_id: int,
    data: AssignmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    """Update an assignment. **Teacher only — must own the course.**"""
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if assignment.course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your assignment")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(assignment, field, value)

    db.commit()
    db.refresh(assignment)
    return assignment


@router.delete("/{assignment_id}", status_code=204)
def delete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    """Delete an assignment. **Teacher only — must own the course.**"""
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if assignment.course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your assignment")

    db.delete(assignment)
    db.commit()


# ── SUBMISSIONS ──────────────────────────────────────────────────────────────


@router.post("/{assignment_id}/submit", response_model=SubmissionOut, status_code=201)
def submit_work(
    assignment_id: int,
    data: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit work for an assignment. **Student only.**"""
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="Only students can submit")

    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    # Prevent duplicate submission
    existing = (
        db.query(Submission)
        .filter(
            Submission.student_id == current_user.id,
            Submission.assignment_id == assignment_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Already submitted. Use PATCH to update.")

    submission = Submission(
        content=data.content,
        student_id=current_user.id,
        assignment_id=assignment_id,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission


@router.get("/{assignment_id}/submissions", response_model=List[SubmissionOut])
def list_submissions(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get submissions for an assignment.
    - **teacher** → all submissions
    - **student** → only own submission
    """
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    query = db.query(Submission).filter(Submission.assignment_id == assignment_id)

    if current_user.role == "student":
        query = query.filter(Submission.student_id == current_user.id)

    return query.all()


@router.patch("/submissions/{submission_id}/grade", response_model=SubmissionOut)
def grade_submission(
    submission_id: int,
    data: SubmissionGrade,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    """Grade a student's submission. **Teacher only — must own the course.**"""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    if submission.assignment.course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your assignment")

    submission.score = data.score
    submission.comment = data.comment
    db.commit()
    db.refresh(submission)
    return submission


@router.get("/submissions/my", response_model=List[SubmissionOut])
def my_submissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all submissions made by the current student."""
    return (
        db.query(Submission)
        .filter(Submission.student_id == current_user.id)
        .all()
    )
