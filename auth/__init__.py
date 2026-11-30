# auth package - everything about logging in and out.
# A Blueprint is a group of related routes. app.py "registers" it so its
# routes become part of the app. Route names start with "auth.", for
# example url_for("auth.login").

from flask import Blueprint

bp = Blueprint("auth", __name__)

# Import the routes at the end so they get attached to "bp"
from auth import routes  # noqa: E402, F401
