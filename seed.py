"""
Run once to populate the database with demo data.
Usage: python seed.py
"""
from datetime import datetime, timedelta

from app.core.database import SessionLocal, engine
from app.core.database import Base
from app.core.security import hash_password
from app.models.assignment import Assignment, Submission
from app.models.course import Course, Enrollment
from app.models.user import User

Base.metadata.create_all(bind=engine)

db = SessionLocal()


def seed():
    # ── Users ────────────────────────────────────────────────────────────────
    teacher1 = User(
        email="aziza@compass.kg",
        username="aziza",
        full_name="Азиза Тилекова",
        hashed_password=hash_password("teacher123"),
        role="teacher",
    )
    teacher2 = User(
        email="nuriya@compass.kg",
        username="nuriya",
        full_name="Нурия Аскарова",
        hashed_password=hash_password("teacher123"),
        role="teacher",
    )
    student1 = User(
        email="m.ulbashev@compass.kg",
        username="matvey",
        full_name="Ульбашев Матвей",
        hashed_password=hash_password("student123"),
        role="student",
    )
    student2 = User(
        email="aizat@compass.kg",
        username="aizat",
        full_name="Айзат Усенова",
        hashed_password=hash_password("student123"),
        role="student",
    )

    db.add_all([teacher1, teacher2, student1, student2])
    db.commit()
    db.refresh(teacher1)
    db.refresh(teacher2)
    db.refresh(student1)
    db.refresh(student2)

    # ── Courses ──────────────────────────────────────────────────────────────
    course1 = Course(
        title="IT и продуктовый дизайн",
        description="UX/UI проектирование, прототипирование в Figma, пользовательские исследования",
        department="IT",
        teacher_id=teacher1.id,
    )
    course2 = Course(
        title="Графический дизайн",
        description="Основы визуальной коммуникации, типографика, брендинг",
        department="Design",
        teacher_id=teacher2.id,
    )
    course3 = Course(
        title="IT-инженерия и программирование",
        description="Python, алгоритмы, базы данных, веб-разработка",
        department="IT",
        teacher_id=teacher1.id,
    )

    db.add_all([course1, course2, course3])
    db.commit()
    db.refresh(course1)
    db.refresh(course2)
    db.refresh(course3)

    # ── Enrollments ──────────────────────────────────────────────────────────
    db.add_all([
        Enrollment(student_id=student1.id, course_id=course1.id),
        Enrollment(student_id=student1.id, course_id=course3.id),
        Enrollment(student_id=student2.id, course_id=course1.id),
        Enrollment(student_id=student2.id, course_id=course2.id),
    ])
    db.commit()

    # ── Assignments ──────────────────────────────────────────────────────────
    a1 = Assignment(
        title="Прототип мобильного приложения в Figma",
        description="Спроектируйте прототип мобильного приложения (минимум 8 экранов) в Figma.",
        deadline=datetime.utcnow() + timedelta(days=2),
        max_score=100,
        course_id=course1.id,
    )
    a2 = Assignment(
        title="UI Kit компонентов — бренд-гайд",
        description="Разработайте UI Kit для вымышленного бренда: минимум 24 компонента.",
        deadline=datetime.utcnow() + timedelta(days=5),
        max_score=100,
        course_id=course2.id,
    )
    a3 = Assignment(
        title="Python: алгоритмы сортировки",
        description="Реализуйте 4 алгоритма сортировки. Сравните по скорости.",
        deadline=datetime.utcnow() + timedelta(days=8),
        max_score=100,
        course_id=course3.id,
    )
    a4 = Assignment(
        title="Wireframes: мобильный UI",
        description="Lo-fi вайрфреймы для 5 ключевых экранов.",
        deadline=datetime.utcnow() - timedelta(days=5),  # already passed
        max_score=100,
        course_id=course1.id,
    )

    db.add_all([a1, a2, a3, a4])
    db.commit()
    db.refresh(a1)
    db.refresh(a4)

    # ── Submissions ──────────────────────────────────────────────────────────
    sub1 = Submission(
        content="https://figma.com/file/demo-wireframes-matvey",
        score=91,
        comment="Отличная структура экранов, логичный user flow!",
        student_id=student1.id,
        assignment_id=a4.id,
        submitted_at=datetime.utcnow() - timedelta(days=6),
    )
    db.add(sub1)
    db.commit()

    print("✅ Seed complete!")
    print("\nDemo accounts:")
    print("  Teacher: aziza@compass.kg / teacher123")
    print("  Teacher: nuriya@compass.kg / teacher123")
    print("  Student: m.ulbashev@compass.kg / student123  (or username: matvey)")
    print("  Student: aizat@compass.kg / student123")
    print("\nOpen Swagger: http://127.0.0.1:8000/docs")


if __name__ == "__main__":
    seed()
    db.close()
