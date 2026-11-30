# admin/routes.py - Admin pages (requirement numbers from the official SRS):
#   - managing user accounts, teachers and students (FR002, FR003)
#   - managing courses and enrollment (FR004)
# EVERY route here has @role_required("admin"): only Admins can open them.

from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from admin import bp
from admin.forms import ResetPasswordForm, UserCreateForm, UserEditForm
from auth.decorators import role_required
from auth.validation import normalize_email
from extensions import db
from models import Student, Teacher, User

USERS_PER_PAGE = 20

# The search/filter/page values of the users list. We pass them along so the
# Admin returns to the same filtered list after activating/deactivating someone.
LIST_ARGS = ("q", "role", "status", "page")


def current_list_args():
    return {key: request.args[key] for key in LIST_ARGS if request.args.get(key)}


def duplicate_message(error):
    """Turn a database 'duplicate' error into a clear message for the Admin.
    (The form already checks for duplicates; this is a safety net in case two
    people save the same email or roll number at the same moment.)"""
    text = str(error.orig)
    if "uq_users_email" in text:
        return "A user with this email already exists. Nothing was saved."
    if "uq_students_roll_no" in text:
        return "This roll number is already used by another student. Nothing was saved."
    return "The data could not be saved because it conflicts with existing data. Nothing was saved."


def fill_profile(user, form):
    """Copy the teacher or student fields from the form into the user's profile.
    Creates the profile if it does not exist yet."""
    if user.role == "teacher":
        if user.teacher is None:
            user.teacher = Teacher()
        user.teacher.department = form.department.data
        user.teacher.designation = form.designation.data
    elif user.role == "student":
        if user.student is None:
            user.student = Student()
        user.student.roll_no = form.roll_no.data
        user.student.program = form.program.data
        user.student.semester = form.semester.data
        user.student.previous_gpa = form.previous_gpa.data  # None if left empty
        user.student.phone = form.phone.data or None


# ---------------------------------------------------------------------------
# Users list with search, filters and pagination
# ---------------------------------------------------------------------------
@bp.route("/users")
@role_required("admin")
def users():
    q = request.args.get("q", "").strip()[:100]
    role = request.args.get("role", "")
    status = request.args.get("status", "")
    page = request.args.get("page", 1, type=int)

    # Join the profile tables so we can search by roll number.
    # selectinload: load the profiles in one extra query (not one per row).
    query = (db.select(User)
             .outerjoin(Student, Student.user_id == User.id)
             .outerjoin(Teacher, Teacher.user_id == User.id)
             .options(selectinload(User.student), selectinload(User.teacher)))

    if q:
        # icontains = "contains, ignoring capital letters". autoescape=True makes
        # characters like % and _ in the search box be treated as normal text.
        query = query.where(or_(User.name.icontains(q, autoescape=True),
                                User.email.icontains(q, autoescape=True),
                                Student.roll_no.icontains(q, autoescape=True)))
    if role in ("admin", "teacher", "student"):
        query = query.where(User.role == role)
    if status == "active":
        query = query.where(User.is_active.is_(True))
    elif status == "inactive":
        query = query.where(User.is_active.is_(False))

    # Newest users first
    query = query.order_by(User.created_at.desc(), User.id.desc())
    pagination = db.paginate(query, page=page, per_page=USERS_PER_PAGE, error_out=False)

    return render_template("admin/users.html", pagination=pagination,
                           q=q, role=role, status=status, list_args=current_list_args())


# ---------------------------------------------------------------------------
# Add User
# ---------------------------------------------------------------------------
@bp.route("/users/new", methods=["GET", "POST"])
@role_required("admin")
def create_user():
    form = UserCreateForm()

    if form.validate_on_submit():
        user = User(name=form.name.data,
                    email=normalize_email(form.email.data),
                    role=form.role.data,
                    is_active=True)
        user.set_password(form.password.data)  # only the hash is saved
        fill_profile(user, form)               # Teacher or Student profile, if needed

        # The user AND the profile are saved with ONE commit (one transaction):
        # either both are saved, or (if anything fails) neither is.
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError as error:
            db.session.rollback()  # undo everything from this attempt
            flash(duplicate_message(error), "danger")
        else:
            flash(f"{user.role.capitalize()} account created for {user.name}.", "success")
            return redirect(url_for("admin.users"))

    return render_template("admin/user_form.html", form=form, user=None)


# ---------------------------------------------------------------------------
# Edit User (role and password are NOT changed here)
# ---------------------------------------------------------------------------
@bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@role_required("admin")
def edit_user(user_id):
    user = db.get_or_404(User, user_id)
    # The role cannot be changed: a teacher's courses or a student's
    # enrollments, attendance and marks belong to that role's profile.
    # Switching role would leave that data pointing at the wrong kind of
    # account. To change someone's role, deactivate the account and create a
    # new one with the correct role.
    form = UserEditForm(user=user)

    if request.method == "GET":
        # Fill the form with the current values
        form.name.data = user.name
        form.email.data = user.email
        if user.teacher:
            form.department.data = user.teacher.department
            form.designation.data = user.teacher.designation
        if user.student:
            form.roll_no.data = user.student.roll_no
            form.program.data = user.student.program
            form.semester.data = user.student.semester
            form.previous_gpa.data = user.student.previous_gpa
            form.phone.data = user.student.phone

    if form.validate_on_submit():
        user.name = form.name.data
        user.email = normalize_email(form.email.data)
        fill_profile(user, form)
        try:
            db.session.commit()
        except IntegrityError as error:
            db.session.rollback()
            flash(duplicate_message(error), "danger")
        else:
            flash(f"Changes saved for {user.name}.", "success")
            return redirect(url_for("admin.users"))

    return render_template("admin/user_form.html", form=form, user=user)


# ---------------------------------------------------------------------------
# Reset Password (the Admin sets a new password for a user)
# ---------------------------------------------------------------------------
@bp.route("/users/<int:user_id>/reset-password", methods=["GET", "POST"])
@role_required("admin")
def reset_password(user_id):
    user = db.get_or_404(User, user_id)
    form = ResetPasswordForm()

    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()
        flash(f"Password reset for {user.name}. Give them the new password securely.", "success")
        return redirect(url_for("admin.users"))

    return render_template("admin/reset_password.html", form=form, user=user)


# ---------------------------------------------------------------------------
# Activate / Deactivate (POST only, protected by the CSRF token)
# ---------------------------------------------------------------------------
@bp.route("/users/<int:user_id>/toggle-active", methods=["POST"])
@role_required("admin")
def toggle_active(user_id):
    user = db.get_or_404(User, user_id)

    if user.id == current_user.id:
        # Stops the Admin from locking themself out of the system
        flash("You cannot deactivate your own account.", "danger")
    else:
        user.is_active = not user.is_active
        db.session.commit()
        state = "activated" if user.is_active else "deactivated"
        flash(f"Account {state}: {user.name}.", "success")

    return redirect(url_for("admin.users", **current_list_args()))
