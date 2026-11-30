# auth/validation.py - shared rules for emails and passwords.
# Used by "flask create-admin" (commands.py) and the Admin forms (admin/forms.py),
# so the rules are written in only one place.

import re

# Simple email format check: something@something.something (no spaces)
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_email(email):
    """Trim spaces and use lowercase, so 'Ali@Mail.com ' and 'ali@mail.com' are the same."""
    return (email or "").strip().lower()


def password_problem(password):
    """Return a message if the password is too weak, or None if it is OK."""
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password):
        return "Password must contain at least one letter."
    if not re.search(r"[0-9]", password):
        return "Password must contain at least one number."
    return None
