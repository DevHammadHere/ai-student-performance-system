# extensions.py - creates the Flask "extensions" in one place.
# They are created here WITHOUT an app, and connected to the app later in
# app.py with init_app(). This avoids "circular imports" (two files that
# need to import each other).

from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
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
