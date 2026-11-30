# Import Flask and render_template (render_template turns an HTML file
# from the "templates" folder into a web page)
from flask import Flask, render_template

# Our settings (secret key, database address) from config.py
from config import Config

# The extensions are created in extensions.py
from extensions import csrf, db, login_manager, migrate

# Create the Flask application
app = Flask(__name__)

# Load the settings from the Config class
app.config.from_object(Config)

# Connect the extensions to this app
db.init_app(app)              # database
migrate.init_app(app, db)     # database migrations
login_manager.init_app(app)   # login sessions
csrf.init_app(app)            # CSRF protection for all forms

# Import the models so Flask-Migrate can "see" all the tables.
# (This import must come after db is set up. The noqa comment tells code
# checkers that the import is used, even though we don't call it directly.)
import models  # noqa: E402, F401

# Register the Blueprints (groups of pages)
from admin import bp as admin_bp  # noqa: E402
from auth import bp as auth_bp  # noqa: E402
from dashboard import bp as dashboard_bp  # noqa: E402
from teacher import bp as teacher_bp  # noqa: E402

app.register_blueprint(auth_bp)        # /login, /logout
app.register_blueprint(dashboard_bp)   # /dashboard
app.register_blueprint(admin_bp)       # /admin/... (Admin only)
app.register_blueprint(teacher_bp)     # /teacher/... (Teachers only)

# Register our terminal commands (flask create-admin)
from commands import register_commands  # noqa: E402

register_commands(app)


# "/" is the homepage address, e.g. http://127.0.0.1:5000/
@app.route("/")
def home():
    # Show templates/index.html to the user
    return render_template("index.html")


# Start the development server only when this file is run directly
# (debug=True shows helpful error pages and reloads after code changes)
if __name__ == "__main__":
    app.run(debug=True)
