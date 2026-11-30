# dashboard/routes.py - the /dashboard page.

from flask import render_template
from flask_login import current_user, login_required
from sqlalchemy.orm import selectinload

from dashboard import bp
from extensions import db
from models import Course, Enrollment, Teacher


@bp.route("/dashboard")
@login_required  # logged-out users are sent to the login page
def index():
    # Students see the courses they are enrolled in (read-only).
    my_courses = []
    if current_user.role == "student" and current_user.student:
        my_courses = db.session.execute(
            db.select(Course).join(Enrollment)
            .where(Enrollment.student_id == current_user.student.id)
            .options(selectinload(Course.teacher).selectinload(Teacher.user))
            .order_by(Course.semester, Course.course_code)).scalars().all()

    # The template shows a different card depending on current_user.role
    return render_template("dashboard.html", my_courses=my_courses)
