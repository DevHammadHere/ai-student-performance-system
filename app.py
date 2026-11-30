# Import Flask and render_template (render_template turns an HTML file
# from the "templates" folder into a web page)
from flask import Flask, render_template

# SQLAlchemy lets us talk to the MySQL database using Python code
from flask_sqlalchemy import SQLAlchemy

# Our settings (secret key, database address) from config.py
from config import Config

# Create the Flask application
app = Flask(__name__)

# Load the settings from the Config class
app.config.from_object(Config)

# Connect SQLAlchemy to the app. We will use "db" later to create tables
# and to read/save data.
db = SQLAlchemy(app)


# "/" is the homepage address, e.g. http://127.0.0.1:5000/
@app.route("/")
def home():
    # Show templates/index.html to the user
    return render_template("index.html")


# Start the development server only when this file is run directly
# (debug=True shows helpful error pages and reloads after code changes)
if __name__ == "__main__":
    app.run(debug=True)
