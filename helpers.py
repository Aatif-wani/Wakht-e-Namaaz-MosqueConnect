import requests

from flask import redirect, render_template, session
from functools import wraps
from cs50 import SQL
from datetime import date, datetime

def apology(message, code=400):
    """Render message as an apology to user."""

    def escape(s):
        """
        Escape special characters.

        https://github.com/jacebrowning/memegen#special-characters
        """
        for old, new in [
            ("-", "--"),
            (" ", "-"),
            ("_", "__"),
            ("?", "~q"),
            ("%", "~p"),
            ("#", "~h"),
            ("/", "~s"),
            ('"', "''"),
        ]:
            s = s.replace(old, new)
        return s

    return render_template("apology.html", top=code, bottom=escape(message)), code


def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function


db = SQL("sqlite:///database.db")


def get_next_prayer(times):
    """Given a prayer_times row (dict), return (name, time_str) of the next upcoming prayer."""

    if not times:
        return None, None

    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")

    prayer_order = ["fajr", "dhuhr", "asr", "maghrib", "isha"]

    for prayer in prayer_order:
        prayer_time_str = times[prayer]

        prayer_datetime = datetime.strptime(f"{today_str} {prayer_time_str}", "%Y-%m-%d %H:%M")

        if prayer_datetime > now:
            return prayer.capitalize(), prayer_time_str

    return "Fajr", times["fajr"]
