# admin package - pages only the Admin can use.
# url_prefix="/admin" means every route here starts with /admin,
# for example "/users" becomes /admin/users.

from flask import Blueprint

bp = Blueprint("admin", __name__, url_prefix="/admin")

# Import the route files at the end so their routes get attached to "bp"
from admin import courses, routes  # noqa: E402, F401
