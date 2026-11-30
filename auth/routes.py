# auth/routes.py - the /login and /logout pages.

from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user

from auth import bp
from auth.forms import LoginForm
from auth.validation import normalize_email
from models import User


@bp.route("/login", methods=["GET", "POST"])
def login():
    # Already logged in? Go straight to the dashboard.
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = LoginForm()

    # validate_on_submit() is True only when the form was sent (POST),
    # all fields are valid, and the CSRF token is correct.
    if form.validate_on_submit():
        email = normalize_email(form.email.data)
        user = User.query.filter_by(email=email).first()

        # Same message whether the email OR the password is wrong,
        # so nobody can find out which emails have accounts.
        if user is None or not user.check_password(form.password.data):
            flash("Invalid email or password.", "danger")
        # Correct password, but the Admin has deactivated this account
        elif not user.is_active:
            flash("Your account is inactive. Contact the Admin.", "danger")
        else:
            login_user(user)
            flash(f"Welcome back, {user.name}!", "success")
            return redirect(url_for("dashboard.index"))

    return render_template("auth/login.html", form=form)


# Logout uses POST (a small form button in the navbar), not a normal link.
# This way, another website cannot log our users out with a hidden link,
# because the POST must include our CSRF token.
@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))
