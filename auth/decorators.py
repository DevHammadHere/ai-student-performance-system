# auth/decorators.py - role_required() limits a page to certain roles.
#
# Usage (put it under @bp.route):
#     @bp.route("/admin/users")
#     @role_required("admin")
#     def manage_users(): ...
#
#     @role_required("admin", "teacher")   # more than one role allowed
#
# - Not logged in   -> sent to the login page
# - Wrong role      -> "403 Forbidden" error

from functools import wraps

from flask import abort
from flask_login import current_user

from extensions import login_manager


def role_required(*roles):
    def decorator(view):
        @wraps(view)  # keeps the original function's name for Flask
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator
