# admin/forms.py - forms used by the Admin to add and edit user accounts.
#
# The teacher fields (department, designation) and student fields (roll number,
# program, semester, GPA, phone) are on the same form. JavaScript in the page
# hides the ones that do not apply, but the REAL checks happen here on the
# server, in validate(), because anyone can switch JavaScript off.

from flask_wtf import FlaskForm
from wtforms import (DecimalField, EmailField, IntegerField, PasswordField,
                     SelectField, StringField, SubmitField)
from wtforms.validators import (DataRequired, EqualTo, Length, NumberRange,
                                Optional, Regexp, ValidationError)

from auth.validation import EMAIL_PATTERN, normalize_email, password_problem
from models import Student, User

ROLE_CHOICES = [("", "-- Select a role --"), ("admin", "Admin"),
                ("teacher", "Teacher"), ("student", "Student")]


def strip_spaces(value):
    """Filter: remove spaces at the start and end of text fields."""
    return value.strip() if isinstance(value, str) else value


def strong_password(form, field):
    """Validator: uses the same password rules as 'flask create-admin'."""
    problem = password_problem(field.data or "")
    if problem:
        raise ValidationError(problem)


class UserFormBase(FlaskForm):
    """Fields shared by the Add User and Edit User forms."""

    # --- common fields ---
    name = StringField("Full name", filters=[strip_spaces],
                       validators=[DataRequired(message="Name is required."), Length(max=100)])
    email = EmailField("Email", filters=[strip_spaces], validators=[
        DataRequired(message="Email is required."),
        Length(max=120),
        Regexp(EMAIL_PATTERN, message="Please enter a valid email address."),
    ])

    # --- teacher fields (required only when role = teacher; checked in validate) ---
    department = StringField("Department", filters=[strip_spaces],
                             validators=[Optional(), Length(max=100)])
    designation = StringField("Designation", filters=[strip_spaces],
                              validators=[Optional(), Length(max=100)])

    # --- student fields (required only when role = student; checked in validate) ---
    roll_no = StringField("Roll number", filters=[strip_spaces],
                          validators=[Optional(), Length(max=30)])
    program = StringField("Program", filters=[strip_spaces],
                          validators=[Optional(), Length(max=100)])
    semester = IntegerField("Semester", validators=[
        Optional(), NumberRange(min=1, max=8, message="Semester must be between 1 and 8.")])
    previous_gpa = DecimalField("Previous GPA (optional)", places=2, validators=[
        Optional(), NumberRange(min=0, max=4, message="GPA must be between 0.00 and 4.00.")])
    phone = StringField("Phone (optional)", filters=[strip_spaces], validators=[
        Optional(), Length(max=20),
        Regexp(r"^[0-9+\-\s]{7,20}$", message="Phone may contain only digits, +, - and spaces (7-20 characters)."),
    ])

    submit = SubmitField("Save")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # The user being edited (None when adding a new user)
        self.user = user

    def selected_role(self):
        """The role this form is for. Add form: chosen in the form. Edit form: the user's role."""
        return self.user.role if self.user else self.role.data

    def validate(self, extra_validators=None):
        # First run the normal field checks (required, length, ranges...)
        ok = super().validate(extra_validators)
        role = self.selected_role()

        # Email must not belong to ANOTHER user
        if self.email.data and not self.email.errors:
            existing = User.query.filter_by(email=normalize_email(self.email.data)).first()
            if existing and (self.user is None or existing.id != self.user.id):
                self.email.errors.append("A user with this email already exists.")
                ok = False

        # Teacher: department and designation are required
        if role == "teacher":
            for field in (self.department, self.designation):
                if not field.data:
                    field.errors.append(f"{field.label.text} is required for teachers.")
                    ok = False

        # Student: roll number, program and semester are required
        if role == "student":
            for field in (self.roll_no, self.program):
                if not field.data:
                    field.errors.append(f"{field.label.text} is required for students.")
                    ok = False
            if self.semester.data is None and not self.semester.errors:
                self.semester.errors.append("Semester is required for students.")
                ok = False

            # Roll number must not belong to ANOTHER student
            if self.roll_no.data and not self.roll_no.errors:
                existing = Student.query.filter_by(roll_no=self.roll_no.data).first()
                own_id = self.user.student.id if (self.user and self.user.student) else None
                if existing and existing.id != own_id:
                    self.roll_no.errors.append("This roll number is already used by another student.")
                    ok = False

        return ok


class UserCreateForm(UserFormBase):
    """Add User: also choose the role and set the first password."""
    role = SelectField("Role", choices=ROLE_CHOICES,
                       validators=[DataRequired(message="Please select a role.")])
    password = PasswordField("Initial password", validators=[
        DataRequired(message="Password is required."), strong_password])
    confirm_password = PasswordField("Confirm password", validators=[
        DataRequired(message="Please type the password again."),
        EqualTo("password", message="Passwords do not match."),
    ])


class UserEditForm(UserFormBase):
    """Edit User: same fields, but no role and no password
    (role cannot be changed; password has its own Reset Password page)."""
    pass


class ResetPasswordForm(FlaskForm):
    password = PasswordField("New password", validators=[
        DataRequired(message="Password is required."), strong_password])
    confirm_password = PasswordField("Confirm new password", validators=[
        DataRequired(message="Please type the password again."),
        EqualTo("password", message="Passwords do not match."),
    ])
    submit = SubmitField("Reset password")
