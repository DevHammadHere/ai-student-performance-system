# dashboard/routes.py - the /dashboard page.

from flask import render_template
from flask_login import login_required

from dashboard import bp


@bp.route("/dashboard")
@login_required  # logged-out users are sent to the login page
def index():
    # The template shows a different card depending on current_user.role
    return render_template("dashboard.html")
