# extensions.py - creates the Flask "extensions" in one place.
# They are created here WITHOUT an app, and connected to the app later in
# app.py with init_app(). This avoids "circular imports" (two files that
# need to import each other).

from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import MetaData

# Naming rules for database constraints (unique keys, foreign keys, checks...).
# Giving every constraint a predictable name lets Flask-Migrate change or
# remove them safely in future migrations.
naming_convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

# db: used to define tables (models) and to read/save data
db = SQLAlchemy(metadata=MetaData(naming_convention=naming_convention))

# migrate: keeps the database structure in sync with models.py
migrate = Migrate()

# login_manager: remembers who is logged in (Flask-Login)
login_manager = LoginManager()
# If a logged-out user opens a protected page, send them to this page
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"  # Bootstrap alert colour

# csrf: protects every form (POST request) against CSRF attacks.
# A hidden secret token is added to each form; requests without it are rejected.
csrf = CSRFProtect()
