# teacher/routes.py - pages for teachers:
#   - "My Courses" (read-only course and student lists, SRS FR004)
#   - Record Attendance and attendance overview (SRS FR005, UC005)
# EVERY route here has @role_required("teacher").
# A teacher only ever sees the courses assigned to them (others -> 404).

from datetime import date, datetime

from flask import abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from auth.decorators import role_required
from extensions import db
from models import Attendance, Course, Enrollment, Student
from services.attendance import attendance_stats, course_attendance_dates
from teacher import bp


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def my_teacher_id():
    """The Teacher profile id of the logged-in user (None if there is no profile)."""
    return current_user.teacher.id if current_user.teacher else None


def own_course_or_404(course_id):
    """Return the course ONLY if it is assigned to the logged-in teacher.
    Otherwise 404 (not 403), so a teacher cannot even find out whether
    another teacher's course exists."""
    course = db.session.get(Course, course_id)
    if course is None or course.teacher_id is None or course.teacher_id != my_teacher_id():
        abort(404)
    return course


def course_enrollments(course_id):
    """All enrollments of a course with their student and user, sorted by roll number."""
    return db.session.execute(
        db.select(Enrollment).join(Student).where(Enrollment.course_id == course_id)
        .options(selectinload(Enrollment.student).selectinload(Student.user))
        .order_by(Student.roll_no)).scalars().all()


def parse_class_date(text):
    """Turn 'YYYY-MM-DD' text into a date. Returns (date, None) if OK,
    or (None, error message) if the text is not a valid date or is in the future."""
    try:
        class_date = datetime.strptime((text or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        return None, "Please choose a valid date (YYYY-MM-DD)."
    if class_date > date.today():
        return None, "Attendance cannot be recorded for a future date."
    return class_date, None


# ---------------------------------------------------------------------------
# My Courses
# ---------------------------------------------------------------------------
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
    course = own_course_or_404(course_id)
    return render_template("teacher/course_detail.html", course=course,
                           enrollments=course_enrollments(course.id))


# ---------------------------------------------------------------------------
# Attendance overview: percentage per student + list of past dates
# ---------------------------------------------------------------------------
@bp.route("/courses/<int:course_id>/attendance")
@role_required("teacher")
def attendance_overview(course_id):
    course = own_course_or_404(course_id)
    enrollments = course_enrollments(course.id)
    return render_template("teacher/attendance_overview.html", course=course,
                           enrollments=enrollments,
                           stats=attendance_stats(e.id for e in enrollments),
                           dates=course_attendance_dates(course.id),
                           threshold=current_app.config["ATTENDANCE_THRESHOLD"])


# ---------------------------------------------------------------------------
# Take (or edit) attendance for one date
# ---------------------------------------------------------------------------
@bp.route("/courses/<int:course_id>/attendance/take", methods=["GET", "POST"])
@role_required("teacher")
def take_attendance(course_id):
    course = own_course_or_404(course_id)
    enrollments = course_enrollments(course.id)

    # The date comes from the form when saving (POST), or from the address
    # bar when opening the page (GET, default = today).
    if request.method == "POST":
        date_text = request.form.get("date")
    else:
        date_text = request.args.get("date") or date.today().isoformat()
    class_date, error = parse_class_date(date_text)

    if error:
        flash(error, "danger")
        if request.method == "POST":
            # Nothing is saved. Back to the page for today.
            return redirect(url_for("teacher.take_attendance", course_id=course.id))
        class_date = date.today()

    # Records already saved for this course on this date: {enrollment_id: Attendance}
    existing = {a.enrollment_id: a for a in db.session.execute(
        db.select(Attendance).where(Attendance.enrollment_id.in_([e.id for e in enrollments]),
                                    Attendance.date == class_date)).scalars()}

    if request.method == "POST":
        # Read one choice per ENROLLED student. We loop over the course's own
        # enrollments, so extra/fake fields sent in the form are simply ignored
        # (a student who is not enrolled can never be added through this form).
        choices = {}
        for e in enrollments:
            value = request.form.get(f"status_{e.id}")
            if value is None:
                continue  # e.g. a student enrolled after the page was opened
            if value not in ("present", "absent", "none"):
                flash("Invalid attendance value. Nothing was saved.", "danger")
                return redirect(url_for("teacher.take_attendance", course_id=course.id,
                                        date=class_date.isoformat()))
            choices[e.id] = value

        created = updated = 0
        for enrollment_id, value in choices.items():
            record = existing.get(enrollment_id)
            if value == "none":
                continue  # "Not recorded" (only offered for students with no record on this date)
            if record:
                if record.status != value:
                    record.status = value
                    updated += 1
            else:
                db.session.add(Attendance(enrollment_id=enrollment_id, date=class_date, status=value))
                created += 1

        # ONE commit = one transaction: all records are saved together, or none.
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Nothing was saved: attendance for this date was changed at the same time "
                  "by someone else. Please open the date again and re-save.", "danger")
            return redirect(url_for("teacher.take_attendance", course_id=course.id,
                                    date=class_date.isoformat()))

        present = sum(1 for v in choices.values() if v == "present")
        absent = sum(1 for v in choices.values() if v == "absent")
        action = "updated" if existing else "saved"
        flash(f"Attendance {action} for {class_date.strftime('%d %b %Y')}: "
              f"{present} present, {absent} absent "
              f"({created} new record(s), {updated} changed).", "success")
        return redirect(url_for("teacher.attendance_overview", course_id=course.id))

    return render_template("teacher/take_attendance.html", course=course, enrollments=enrollments,
                           class_date=class_date, existing=existing, today=date.today())
