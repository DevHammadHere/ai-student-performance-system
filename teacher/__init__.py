# teacher package - pages only teachers can use.
# Every route here starts with /teacher, for example /teacher/courses.

from flask import Blueprint

bp = Blueprint("teacher", __name__, url_prefix="/teacher")

from teacher import routes  # noqa: E402, F401
