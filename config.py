# config.py - all the app's settings in one place.
# Secret values are read from the .env file, so they are not written in the code.

import os

from dotenv import load_dotenv

# Read the .env file (in the project folder) and put its values into the environment
load_dotenv()


class Config:
    # Used by Flask to protect sessions and forms
    SECRET_KEY = os.environ.get("SECRET_KEY")

    # Tells SQLAlchemy how to connect to our MySQL database
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")

    # Turn off an old SQLAlchemy feature we do not need (saves memory)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Minimum attendance percentage (SRS FR011, default 75%).
    # Students below this are highlighted as at risk. Change it here if needed.
    ATTENDANCE_THRESHOLD = 75
