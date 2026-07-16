from datetime import datetime

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session

from database import (
    Base,
    engine,
    get_db
)

from models import (
    Student,
    Course,
    Enrollment
)

from schemas import (
    EnrollmentCreate,
    EnrollmentResponse,
    StudentCoursesResponse
)



Base.metadata.create_all(
    bind=engine
)


app = FastAPI(
    title="Course Registration API"
)


@app.post(
    "/enrollments",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_enrollment(
    enrollment_data: EnrollmentCreate,
    db: Session = Depends(get_db)
):


    student = db.query(Student).filter(
        Student.id == enrollment_data.student_id
    ).first()


    if not student:

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )


    if student.status != "ACTIVE":

        raise HTTPException(
            status_code=400,
            detail="Student is inactive"
        )



    course = db.query(Course).filter(
        Course.id == enrollment_data.course_id
    ).first()


    if not course:

        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )


    if course.status != "OPEN":

        raise HTTPException(
            status_code=400,
            detail="Course is closed"
        )


    existing_enrollment = db.query(
        Enrollment
    ).filter(
        Enrollment.student_id == enrollment_data.student_id,
        Enrollment.course_id == enrollment_data.course_id
    ).first()


    if existing_enrollment:

        raise HTTPException(
            status_code=400,
            detail="Student has already enrolled in this course"
        )


    current_count = db.query(
        Enrollment
    ).filter(
        Enrollment.course_id == enrollment_data.course_id
    ).count()


    if current_count >= course.max_students:

        raise HTTPException(
            status_code=400,
            detail="Course is full"
        )


    new_enrollment = Enrollment(

        student_id=enrollment_data.student_id,

        course_id=enrollment_data.course_id,

        enrolled_at=datetime.now()
    )



    db.add(new_enrollment)

    db.commit()

    db.refresh(new_enrollment)


    return new_enrollment

@app.get(
    "/students/{student_id}/courses",
    response_model=StudentCoursesResponse
)
def get_student_courses(
    student_id: int,
    db: Session = Depends(get_db)
):


    student = db.query(Student).filter(
        Student.id == student_id
    ).first()


    if not student:

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )


    enrollments = db.query(
        Enrollment
    ).filter(
        Enrollment.student_id == student_id
    ).all()



    courses = []


    for enrollment in enrollments:

        courses.append(
            enrollment.course
        )



    return {

        "student_id": student.id,

        "full_name": student.full_name,

        "courses": courses

    }