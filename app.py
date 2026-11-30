# Import Flask and render_template (render_template turns an HTML file
# from the "templates" folder into a web page)
from flask import Flask, render_template

# Our settings (secret key, database address) from config.py
from config import Config

# The database (db) and migration tool (migrate) are created in extensions.py
from extensions import db, migrate

# Create the Flask application
app = Flask(__name__)

# Load the settings from the Config class
app.config.from_object(Config)

# Connect the database and the migration tool to this app
db.init_app(app)
migrate.init_app(app, db)

# Import the models so Flask-Migrate can "see" all the tables.
# (This import must come after db is set up. The noqa comment tells code
# checkers that the import is used, even though we don't call it directly.)
import models  # noqa: E402, F401


# "/" is the homepage address, e.g. http://127.0.0.1:5000/
@app.route("/")
def home():
    # Show templates/index.html to the user
    return render_template("index.html")


# Start the development server only when this file is run directly
# (debug=True shows helpful error pages and reloads after code changes)
if __name__ == "__main__":
    app.run(debug=True)
