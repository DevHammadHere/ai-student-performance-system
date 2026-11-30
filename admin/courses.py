# admin/courses.py - Admin pages for courses and enrollment (SRS FR004).
# These routes belong to the same "admin" Blueprint as admin/routes.py.
# EVERY route here has @role_required("admin").

from flask import current_app, flash, redirect, render_template, request, url_for
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from admin import bp
from admin.forms import CourseForm
from auth.decorators import role_required
from extensions import db
from models import Assessment, Attendance, Course, Enrollment, Mark, Student, Teacher, User
from services.attendance import attendance_stats

COURSES_PER_PAGE = 20
MAX_CANDIDATES = 200  # most students shown at once in the "Enroll students" list


def teacher_choices(course=None):
    """Dropdown options: 'Not assigned' + all ACTIVE teachers (sorted by name).
    When editing, the course's current teacher is kept in the list even if
    their account was deactivated, so saving the form does not silently
    remove them. They are marked "(inactive)"."""
    teachers = db.session.execute(
        db.select(Teacher).join(User).where(User.is_active.is_(True)).order_by(User.name)
    ).scalars().all()
    choices = [(0, "-- Not assigned --")]
    choices += [(t.id, f"{t.user.name} ({t.department})") for t in teachers]
    current = course.teacher if course else None
    if current and current not in teachers:
        choices.append((current.id, f"{current.user.name} ({current.department}) (inactive)"))
    return choices


def enrolled_counts(course_ids):
    """{course_id: number of enrolled students} for the given courses, in one query."""
    if not course_ids:
        return {}
    rows = db.session.execute(
        db.select(Enrollment.course_id, func.count(Enrollment.id))
        .where(Enrollment.course_id.in_(course_ids))
        .group_by(Enrollment.course_id))
    return dict(rows.all())


# ---------------------------------------------------------------------------
# Courses list with search, semester filter and pagination
# ---------------------------------------------------------------------------
@bp.route("/courses")
@role_required("admin")
def courses():
    q = request.args.get("q", "").strip()[:100]
    semester = request.args.get("semester", type=int)
    page = request.args.get("page", 1, type=int)

    query = db.select(Course).options(selectinload(Course.teacher).selectinload(Teacher.user))
    if q:
        query = query.where(or_(Course.course_code.icontains(q, autoescape=True),
                                Course.title.icontains(q, autoescape=True)))
    if semester in range(1, 9):
        query = query.where(Course.semester == semester)
    query = query.order_by(Course.semester, Course.course_code)

    pagination = db.paginate(query, page=page, per_page=COURSES_PER_PAGE, error_out=False)
    counts = enrolled_counts([c.id for c in pagination.items])

    list_args = {k: v for k, v in (("q", q), ("semester", semester)) if v}
    return render_template("admin/courses.html", pagination=pagination, counts=counts,
                           q=q, semester=semester, list_args=list_args)


# ---------------------------------------------------------------------------
# Add / Edit course
# ---------------------------------------------------------------------------
@bp.route("/courses/new", methods=["GET", "POST"])
@role_required("admin")
def create_course():
    form = CourseForm()
    form.teacher_id.choices = teacher_choices()

    if form.validate_on_submit():
        course = Course(course_code=form.course_code.data, title=form.title.data,
                        credit_hours=form.credit_hours.data, semester=form.semester.data,
                        teacher_id=form.teacher_id.data or None)  # 0 -> None (not assigned)
        db.session.add(course)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("A course with this code already exists. Nothing was saved.", "danger")
        else:
            flash(f"Course {course.course_code} created.", "success")
            return redirect(url_for("admin.course_detail", course_id=course.id))

    return render_template("admin/course_form.html", form=form, course=None)


@bp.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@role_required("admin")
def edit_course(course_id):
    course = db.get_or_404(Course, course_id)
    form = CourseForm(obj=course, course=course)  # obj=course fills the form with current values
    form.teacher_id.choices = teacher_choices(course)
    if request.method == "GET":
        form.teacher_id.data = course.teacher_id or 0

    if form.validate_on_submit():
        course.course_code = form.course_code.data
        course.title = form.title.data
        course.credit_hours = form.credit_hours.data
        course.semester = form.semester.data
        course.teacher_id = form.teacher_id.data or None
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("A course with this code already exists. Nothing was saved.", "danger")
        else:
            flash(f"Changes saved for {course.course_code}.", "success")
            return redirect(url_for("admin.course_detail", course_id=course.id))

    return render_template("admin/course_form.html", form=form, course=course)


# ---------------------------------------------------------------------------
# Course detail: course info, enrolled students, and "Enroll students"
# ---------------------------------------------------------------------------
@bp.route("/courses/<int:course_id>")
@role_required("admin")
def course_detail(course_id):
    course = db.get_or_404(Course, course_id)

    # Students already enrolled in this course
    enrollments = db.session.execute(
        db.select(Enrollment).join(Student).where(Enrollment.course_id == course.id)
        .options(selectinload(Enrollment.student).selectinload(Student.user))
        .order_by(Student.roll_no)
    ).scalars().all()

    # Filters for the "Enroll students" list
    q = request.args.get("q", "").strip()[:100]
    semester = request.args.get("semester", type=int)
    program = request.args.get("program", "").strip()

    # ACTIVE students who are NOT yet enrolled in this course
    already = db.select(Enrollment.student_id).where(Enrollment.course_id == course.id)
    candidates_q = (db.select(Student).join(User)
                    .where(User.is_active.is_(True), Student.id.not_in(already))
                    .options(selectinload(Student.user)))
    if q:
        candidates_q = candidates_q.where(or_(User.name.icontains(q, autoescape=True),
                                              Student.roll_no.icontains(q, autoescape=True)))
    if semester in range(1, 9):
        candidates_q = candidates_q.where(Student.semester == semester)
    if program:
        candidates_q = candidates_q.where(Student.program == program)
    candidates = db.session.execute(
        candidates_q.order_by(Student.roll_no).limit(MAX_CANDIDATES + 1)).scalars().all()
    too_many = len(candidates) > MAX_CANDIDATES
    candidates = candidates[:MAX_CANDIDATES]

    # Program names for the filter dropdown
    programs = db.session.execute(
        db.select(Student.program).join(User).where(User.is_active.is_(True))
        .distinct().order_by(Student.program)).scalars().all()

    return render_template("admin/course_detail.html", course=course, enrollments=enrollments,
                           candidates=candidates, too_many=too_many, max_candidates=MAX_CANDIDATES,
                           programs=programs, q=q, semester=semester, program=program,
                           # Attendance overview (read-only, FR005)
                           stats=attendance_stats(e.id for e in enrollments),
                           threshold=current_app.config["ATTENDANCE_THRESHOLD"])


# ---------------------------------------------------------------------------
# Enroll several students at once (one transaction)
# ---------------------------------------------------------------------------
@bp.route("/courses/<int:course_id>/enroll", methods=["POST"])
@role_required("admin")
def enroll_students(course_id):
    course = db.get_or_404(Course, course_id)

    # The ticked checkboxes arrive as a list of student ids (text) -> numbers
    ids = {int(v) for v in request.form.getlist("student_ids") if v.isdigit()}
    if not ids:
        flash("Select at least one student to enroll.", "warning")
        return redirect(url_for("admin.course_detail", course_id=course.id))

    # Never trust the browser: check again that each student exists, is active
    # and is not already enrolled in this course.
    already = db.select(Enrollment.student_id).where(Enrollment.course_id == course.id)
    valid = db.session.execute(
        db.select(Student).join(User)
        .where(Student.id.in_(ids), User.is_active.is_(True), Student.id.not_in(already))
    ).scalars().all()
    skipped = len(ids) - len(valid)

    for student in valid:
        db.session.add(Enrollment(student=student, course=course))
    try:
        db.session.commit()  # all enrollments are saved together, or none
    except IntegrityError:
        db.session.rollback()
        flash("Nothing was saved: one of the students was enrolled at the same moment by "
              "someone else. Please try again.", "danger")
        return redirect(url_for("admin.course_detail", course_id=course.id))

    if valid:
        flash(f"{len(valid)} student(s) enrolled in {course.course_code}.", "success")
    if skipped:
        flash(f"{skipped} selected student(s) were skipped (already enrolled, inactive or not found).",
              "warning")
    return redirect(url_for("admin.course_detail", course_id=course.id))


# ---------------------------------------------------------------------------
# Remove one enrollment (only if it has no academic history)
# ---------------------------------------------------------------------------
@bp.route("/courses/<int:course_id>/enrollments/<int:enrollment_id>/remove", methods=["POST"])
@role_required("admin")
def remove_enrollment(course_id, enrollment_id):
    enrollment = db.session.execute(
        db.select(Enrollment).where(Enrollment.id == enrollment_id,
                                    Enrollment.course_id == course_id)).scalar_one_or_none()
    if enrollment is None:
        flash("That enrollment was not found.", "warning")
        return redirect(url_for("admin.course_detail", course_id=course_id))

    student = enrollment.student
    attendance_count = db.session.scalar(
        db.select(func.count(Attendance.id)).where(Attendance.enrollment_id == enrollment.id))
    marks_count = db.session.scalar(
        db.select(func.count(Mark.id)).join(Assessment)
        .where(Mark.student_id == student.id, Assessment.course_id == course_id))

    # Protect academic history: removing the enrollment would also delete
    # (cascade) the attendance records, and leave marks for a course the
    # student is no longer in. So we refuse.
    if attendance_count or marks_count:
        flash(f"Cannot remove {student.user.name} ({student.roll_no}): this student already has "
              f"{attendance_count} attendance record(s) and {marks_count} mark(s) in this course. "
              f"Removing the enrollment would destroy that academic history.", "danger")
    else:
        db.session.delete(enrollment)
        db.session.commit()
        flash(f"{student.user.name} ({student.roll_no}) was removed from the course.", "success")
    return redirect(url_for("admin.course_detail", course_id=course_id))


# ---------------------------------------------------------------------------
# Delete course (only if it has no enrollments and no assessments)
# ---------------------------------------------------------------------------
@bp.route("/courses/<int:course_id>/delete", methods=["POST"])
@role_required("admin")
def delete_course(course_id):
    course = db.get_or_404(Course, course_id)
    n_enrollments = db.session.scalar(
        db.select(func.count(Enrollment.id)).where(Enrollment.course_id == course.id))
    n_assessments = db.session.scalar(
        db.select(func.count(Assessment.id)).where(Assessment.course_id == course.id))

    if n_enrollments or n_assessments:
        flash(f"Cannot delete {course.course_code}: it has {n_enrollments} enrolled student(s) "
              f"and {n_assessments} assessment(s). Remove the enrollments first; courses with "
              f"assessments are kept to protect academic records.", "danger")
        return redirect(url_for("admin.course_detail", course_id=course.id))

    code = course.course_code
    db.session.delete(course)
    db.session.commit()
    flash(f"Course {code} deleted.", "success")
    return redirect(url_for("admin.courses"))
