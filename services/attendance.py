# services/attendance.py - attendance numbers (SRS FR005).
#
# This is the ONE place where attendance percentage is calculated.
# The teacher pages, the admin page and the student dashboard use it now;
# the alerts (FR011) and the ML model (FR009) will use it later.

from dataclasses import dataclass

from flask import current_app
from sqlalchemy import case, func

from extensions import db
from models import Attendance, Enrollment


@dataclass
class AttendanceStats:
    """Attendance numbers for ONE student in ONE course (one enrollment)."""
    total: int = 0     # classes recorded for this student
    present: int = 0   # classes the student attended

    @property
    def absent(self):
        return self.total - self.present

    @property
    def percentage(self):
        """Present / total x 100, rounded to 1 decimal.
        Returns None when there are no classes yet, so we never divide by zero."""
        if self.total == 0:
            return None
        return round(self.present * 100 / self.total, 1)

    @property
    def below_threshold(self):
        """True if the student is below the minimum attendance (e.g. 75%).
        A student with no classes yet is NOT flagged (there is nothing to judge)."""
        pct = self.percentage
        return pct is not None and pct < current_app.config["ATTENDANCE_THRESHOLD"]


def attendance_stats(enrollment_ids):
    """Return {enrollment_id: AttendanceStats} for the given enrollments.

    Uses ONE database query for all of them (not one query per student).
    Enrollments with no attendance records get AttendanceStats(0, 0).
    """
    ids = list(enrollment_ids)
    stats = {eid: AttendanceStats() for eid in ids}
    if not ids:
        return stats

    rows = db.session.execute(
        db.select(
            Attendance.enrollment_id,
            func.count(Attendance.id),                                    # all classes
            func.sum(case((Attendance.status == "present", 1), else_=0)),  # present only
        )
        .where(Attendance.enrollment_id.in_(ids))
        .group_by(Attendance.enrollment_id)
    )
    for enrollment_id, total, present in rows:
        stats[enrollment_id] = AttendanceStats(total=int(total), present=int(present or 0))
    return stats


def course_attendance_dates(course_id):
    """Past attendance dates of a course, newest first, with counts:
    a list of (date, present_count, total_count)."""
    rows = db.session.execute(
        db.select(
            Attendance.date,
            func.sum(case((Attendance.status == "present", 1), else_=0)),
            func.count(Attendance.id),
        )
        .join(Enrollment, Enrollment.id == Attendance.enrollment_id)
        .where(Enrollment.course_id == course_id)
        .group_by(Attendance.date)
        .order_by(Attendance.date.desc())
    )
    return [(d, int(present or 0), int(total)) for d, present, total in rows]
