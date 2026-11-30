# dashboard package - the page users see after logging in.
# Route names start with "dashboard.", for example url_for("dashboard.index").

from flask import Blueprint

bp = Blueprint("dashboard", __name__)

from dashboard import routes  # noqa: E402, F401
