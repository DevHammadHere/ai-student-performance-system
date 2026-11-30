# models.py - the database tables, written as Python classes.
# Each class = one table, each db.Column = one column in that table.
# Flask-Migrate reads these classes to create/update the real tables.
#
# Rules of thumb used below:
#   nullable=False           -> the column must always have a value
#   unique=True              -> no two rows can have the same value
#   db.ForeignKey(...)       -> links a row to a row in another table
#   ondelete="CASCADE"       -> if the linked row is deleted, delete this row too
#   db.CheckConstraint(...)  -> the database rejects values that break the rule
#   server_default=now()     -> the database fills in the current date/time

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db, login_manager


# ---------------------------------------------------------------------------
# User: everyone who can log in (admin, teacher or student)
# ---------------------------------------------------------------------------
# UserMixin adds the methods Flask-Login needs (is_authenticated, get_id, ...).
# Our is_active COLUMN replaces UserMixin's is_active, so Flask-Login refuses
# to log in users whose is_active is False.
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    # We store only a HASH of the password, never the password itself
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    # Admin can deactivate an account instead of deleting it
    is_active = db.Column(db.Boolean, nullable=False, default=True, server_default=db.true())
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    __table_args__ = (
        db.CheckConstraint("role IN ('admin', 'teacher', 'student')", name="role_valid"),
    )

    # One user can have at most one teacher profile or one student profile
    teacher = db.relationship("Teacher", back_populates="user", uselist=False,
                              cascade="all, delete-orphan", passive_deletes=True)
    student = db.relationship("Student", back_populates="user", uselist=False,
                              cascade="all, delete-orphan", passive_deletes=True)

    def set_password(self, password):
        """Turn the plain password into a secure hash and store the hash."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Return True if the given password matches the stored hash."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.id} {self.email} ({self.role})>"


# ---------------------------------------------------------------------------
# Teacher: extra details for users whose role is "teacher"
# ---------------------------------------------------------------------------
class Teacher(db.Model):
    __tablename__ = "teachers"

    id = db.Column(db.Integer, primary_key=True)
    # unique=True: one user can have only one teacher profile
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"),
                        unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    designation = db.Column(db.String(100), nullable=False)  # e.g. Lecturer

    user = db.relationship("User", back_populates="teacher")
    courses = db.relationship("Course", back_populates="teacher", passive_deletes=True)

    def __repr__(self):
        return f"<Teacher {self.id} user_id={self.user_id}>"


# ---------------------------------------------------------------------------
# Student: extra details for users whose role is "student"
# ---------------------------------------------------------------------------
class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"),
                        unique=True, nullable=False)
    roll_no = db.Column(db.String(30), unique=True, nullable=False)
    program = db.Column(db.String(100), nullable=False)  # e.g. BS IT
    semester = db.Column(db.Integer, nullable=False)
    # Numeric(3, 2) stores numbers like 3.45 exactly. Can be empty (new students).
    previous_gpa = db.Column(db.Numeric(3, 2), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    __table_args__ = (
        db.CheckConstraint("semester BETWEEN 1 AND 8", name="semester_range"),
        db.CheckConstraint("previous_gpa IS NULL OR previous_gpa BETWEEN 0 AND 4",
                           name="previous_gpa_range"),
    )

    user = db.relationship("User", back_populates="student")
    enrollments = db.relationship("Enrollment", back_populates="student",
                                  cascade="all, delete-orphan", passive_deletes=True)
    marks = db.relationship("Mark", back_populates="student",
                            cascade="all, delete-orphan", passive_deletes=True)

    def __repr__(self):
        return f"<Student {self.id} {self.roll_no}>"


# ---------------------------------------------------------------------------
# Course: a subject taught in a semester, optionally assigned to a teacher
# ---------------------------------------------------------------------------
class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)  # e.g. IT-401
    title = db.Column(db.String(150), nullable=False)
    credit_hours = db.Column(db.Integer, nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    # Can be empty until the admin assigns a teacher.
    # If the teacher is deleted, the course stays and teacher_id becomes empty.
    teacher_id = db.Column(db.Integer, db.ForeignKey("teachers.id", ondelete="SET NULL"),
                           nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    __table_args__ = (
        db.CheckConstraint("credit_hours > 0", name="credit_hours_positive"),
        db.CheckConstraint("semester BETWEEN 1 AND 8", name="semester_range"),
    )

    teacher = db.relationship("Teacher", back_populates="courses")
    enrollments = db.relationship("Enrollment", back_populates="course",
                                  cascade="all, delete-orphan", passive_deletes=True)
    assessments = db.relationship("Assessment", back_populates="course",
                                  cascade="all, delete-orphan", passive_deletes=True)

    def __repr__(self):
        return f"<Course {self.id} {self.course_code}>"


# ---------------------------------------------------------------------------
# Enrollment: links a student to a course they are taking
# ---------------------------------------------------------------------------
class Enrollment(db.Model):
    __tablename__ = "enrollments"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"),
                           nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"),
                          nullable=False)
    enrolled_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    # A student can be enrolled in the same course only once
    __table_args__ = (
        db.UniqueConstraint("student_id", "course_id", name="uq_enrollments_student_course"),
    )

    student = db.relationship("Student", back_populates="enrollments")
    course = db.relationship("Course", back_populates="enrollments")
    attendance_records = db.relationship("Attendance", back_populates="enrollment",
                                         cascade="all, delete-orphan", passive_deletes=True)

    def __repr__(self):
        return f"<Enrollment {self.id} student={self.student_id} course={self.course_id}>"


# ---------------------------------------------------------------------------
# Attendance: present/absent for one enrollment on one date
# ---------------------------------------------------------------------------
class Attendance(db.Model):
    __tablename__ = "attendance"

    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey("enrollments.id", ondelete="CASCADE"),
                              nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    __table_args__ = (
        # Only one attendance record per enrollment per day
        db.UniqueConstraint("enrollment_id", "date", name="uq_attendance_enrollment_date"),
        db.CheckConstraint("status IN ('present', 'absent')", name="status_valid"),
    )

    enrollment = db.relationship("Enrollment", back_populates="attendance_records")

    def __repr__(self):
        return f"<Attendance {self.id} enrollment={self.enrollment_id} {self.date} {self.status}>"


# ---------------------------------------------------------------------------
# Assessment: a quiz, assignment, midterm or final in a course
# ---------------------------------------------------------------------------
class Assessment(db.Model):
    __tablename__ = "assessments"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"),
                          nullable=False)
    # "type" is the column name in the database; in Python we call it assessment_type
    # because "type" is a built-in Python name.
    assessment_type = db.Column("type", db.String(20), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    total_marks = db.Column(db.Numeric(6, 2), nullable=False)
    date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    __table_args__ = (
        db.CheckConstraint("type IN ('quiz', 'assignment', 'midterm', 'final')",
                           name="type_valid"),
        db.CheckConstraint("total_marks > 0", name="total_marks_positive"),
    )

    course = db.relationship("Course", back_populates="assessments")
    marks = db.relationship("Mark", back_populates="assessment",
                            cascade="all, delete-orphan", passive_deletes=True)

    def __repr__(self):
        return f"<Assessment {self.id} {self.assessment_type} '{self.title}'>"


# ---------------------------------------------------------------------------
# Mark: the marks one student obtained in one assessment
# ---------------------------------------------------------------------------
class Mark(db.Model):
    __tablename__ = "marks"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("assessments.id", ondelete="CASCADE"),
                              nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"),
                           nullable=False)
    obtained_marks = db.Column(db.Numeric(6, 2), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    __table_args__ = (
        # Only one mark per student per assessment
        db.UniqueConstraint("assessment_id", "student_id", name="uq_marks_assessment_student"),
        # Marks cannot be negative. (The rule "not more than total_marks" needs the
        # assessments table, so it will be checked in the Python code when marks are entered.)
        db.CheckConstraint("obtained_marks >= 0", name="obtained_marks_non_negative"),
    )

    assessment = db.relationship("Assessment", back_populates="marks")
    student = db.relationship("Student", back_populates="marks")

    def __repr__(self):
        return f"<Mark {self.id} student={self.student_id} assessment={self.assessment_id} {self.obtained_marks}>"


# ---------------------------------------------------------------------------
# Flask-Login: how to find the logged-in user on each request
# ---------------------------------------------------------------------------
@login_manager.user_loader
def load_user(user_id):
    """Flask-Login stores only the user's id in the session. On every request
    it calls this function to get the full User back from the database."""
    user = db.session.get(User, int(user_id))
    # If the admin deactivated the account, end the session straight away
    if user is None or not user.is_active:
        return None
    return user
