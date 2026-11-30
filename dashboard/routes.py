# dashboard/routes.py - the /dashboard page.

from flask import current_app, render_template
from flask_login import current_user, login_required
from sqlalchemy.orm import selectinload

from dashboard import bp
from extensions import db
from models import Course, Enrollment, Teacher
from services.attendance import attendance_stats


@bp.route("/dashboard")
@login_required  # logged-out users are sent to the login page
def index():
    # Students see their OWN enrolled courses and attendance (read-only).
    my_enrollments, stats = [], {}
    if current_user.role == "student" and current_user.student:
        my_enrollments = db.session.execute(
            db.select(Enrollment).join(Course)
            .where(Enrollment.student_id == current_user.student.id)
            .options(selectinload(Enrollment.course).selectinload(Course.teacher)
                     .selectinload(Teacher.user))
            .order_by(Course.semester, Course.course_code)).scalars().all()
        stats = attendance_stats(e.id for e in my_enrollments)

    # The template shows a different card depending on current_user.role
    return render_template("dashboard.html", my_enrollments=my_enrollments, stats=stats,
                           threshold=current_app.config["ATTENDANCE_THRESHOLD"])
