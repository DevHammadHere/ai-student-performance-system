# teacher/routes.py - "My Courses" for teachers (read-only, SRS FR004).
# EVERY route here has @role_required("teacher").
# A teacher only ever sees the courses assigned to them.

from flask import abort, render_template
from flask_login import current_user
from sqlalchemy import func
from sqlalchemy.orm import selectinload

from auth.decorators import role_required
from extensions import db
from models import Course, Enrollment, Student
from teacher import bp


def my_teacher_id():
    """The Teacher profile id of the logged-in user (None if there is no profile)."""
    return current_user.teacher.id if current_user.teacher else None


@bp.route("/courses")
@role_required("teacher")
def my_courses():
    courses = db.session.execute(
        db.select(Course).where(Course.teacher_id == my_teacher_id())
        .order_by(Course.semester, Course.course_code)).scalars().all()
    # Number of enrolled students per course, in one query
    counts = dict(db.session.execute(
        db.select(Enrollment.course_id, func.count(Enrollment.id))
        .where(Enrollment.course_id.in_([c.id for c in courses]))
        .group_by(Enrollment.course_id)).all()) if courses else {}
    return render_template("teacher/courses.html", courses=courses, counts=counts)


@bp.route("/courses/<int:course_id>")
@role_required("teacher")
def course_detail(course_id):
    course = db.session.get(Course, course_id)
    # 404 (not 403) for a course that is not theirs, so a teacher cannot even
    # find out whether another teacher's course exists.
    if course is None or course.teacher_id is None or course.teacher_id != my_teacher_id():
        abort(404)

    enrollments = db.session.execute(
        db.select(Enrollment).join(Student).where(Enrollment.course_id == course.id)
        .options(selectinload(Enrollment.student).selectinload(Student.user))
        .order_by(Student.roll_no)).scalars().all()
    return render_template("teacher/course_detail.html", course=course, enrollments=enrollments)
