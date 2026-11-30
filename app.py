# Import Flask and render_template (render_template turns an HTML file
# from the "templates" folder into a web page)
from flask import Flask, render_template

# Create the Flask application
app = Flask(__name__)


# "/" is the homepage address, e.g. http://127.0.0.1:5000/
@app.route("/")
def home():
    # Show templates/index.html to the user
    return render_template("index.html")


# Start the development server only when this file is run directly
# (debug=True shows helpful error pages and reloads after code changes)
if __name__ == "__main__":
    app.run(debug=True)
