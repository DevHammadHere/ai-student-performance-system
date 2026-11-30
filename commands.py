# commands.py - our own terminal commands, run with "flask <command>".
#
#   flask create-admin   -> creates an Admin account (asks for name, email, password)
#
# There is no public sign-up page: the first Admin is created here, and the
# Admin creates all other accounts inside the app (see SRS FR-05).

import re

import click

from extensions import db
from models import User

# Simple email format check: something@something.something (no spaces)
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def password_problem(password):
    """Return a message if the password is too weak, or None if it is OK."""
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password):
        return "Password must contain at least one letter."
    if not re.search(r"[0-9]", password):
        return "Password must contain at least one number."
    return None


@click.command("create-admin")
def create_admin():
    """Create an Admin user account."""
    # Name
    name = click.prompt("Full name").strip()
    while not name or len(name) > 100:
        click.echo("Name is required (max 100 characters).")
        name = click.prompt("Full name").strip()

    # Email: valid format and not already used
    while True:
        email = click.prompt("Email").strip().lower()
        if not EMAIL_PATTERN.match(email) or len(email) > 120:
            click.echo("That is not a valid email address.")
        elif User.query.filter_by(email=email).first():
            click.echo("A user with this email already exists.")
        else:
            break

    # Password: hidden while typing, asked twice, must be strong enough
    while True:
        password = click.prompt("Password", hide_input=True, confirmation_prompt=True)
        problem = password_problem(password)
        if problem:
            click.echo(problem)
        else:
            break

    admin = User(name=name, email=email, role="admin", is_active=True)
    admin.set_password(password)  # only the hash is saved
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Admin account created for {name} <{email}>.")


def register_commands(app):
    """Add our commands to the app (called from app.py)."""
    app.cli.add_command(create_admin)
