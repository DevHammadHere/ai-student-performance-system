# auth/forms.py - the login form, built with Flask-WTF.
# Flask-WTF checks the fields for us and adds a hidden CSRF token.

from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length


class LoginForm(FlaskForm):
    email = EmailField("Email", validators=[
        DataRequired(message="Please enter your email."),
        Length(max=120),
    ])
    password = PasswordField("Password", validators=[
        DataRequired(message="Please enter your password."),
    ])
    submit = SubmitField("Log in")
