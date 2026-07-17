import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import apology, login_required,get_next_prayer
import requests
from datetime import date

# Configure application
app = Flask(__name__)


# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///database.db")


# it is called in @app.route("/mosque/<int:mosque_id>") at end

def fetch_and_store_prayer_times(mosque_id, city):
    """Fetch today's prayer times from AlAdhan API and store them for this mosque."""

    today = date.today().isoformat()  # e.g. "2026-07-13"

    # Check if we already fetched today's timings for this mosque
    existing = db.execute(
        "SELECT id FROM prayer_times WHERE mosque_id = ? AND prayer_date = ?",
        mosque_id, today
    )

    if len(existing) > 0:
        return  # already have today's timings, no need to call the API again

    response = requests.get(
        "https://api.aladhan.com/v1/timingsByCity",
        params={
            "city": city,
            "country": "India",
            "method": 2
        }
    )
    # .json() converts that text into an actual Python dictionary you can work with using [ ] to grab values.

    data = response.json()
    timings = data["data"]["timings"]

    db.execute(
        """
        INSERT INTO prayer_times
        (mosque_id, prayer_date, fajr, sunrise, dhuhr, asr, maghrib, isha, source)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        mosque_id,
        today,
        timings["Fajr"],
        timings["Sunrise"],
        timings["Dhuhr"],
        timings["Asr"],
        timings["Maghrib"],
        timings["Isha"],
        "api"
    )

@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)


        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["password_hash"], request.form.get("password")
        ):
            return apology("invalid username or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        if rows[0]["role"] == "admin":
            return redirect("/")

        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""

    session.clear()

    if request.method == "POST":

        if not request.form.get("username"):
            return apology("must provide username", 400)
        elif not request.form.get("email"):
            return apology("must provide email", 400)

        elif not request.form.get("password"):
            return apology("must provide password", 400)

        elif not request.form.get("confirmation"):
            return apology("must confirm password", 400)

        elif request.form.get("password") != request.form.get("confirmation"):
            return apology("passwords must match", 400)

        username = request.form.get("username")
        password = generate_password_hash(request.form.get("password"))
        email = request.form.get("email")


        ro = db.execute(
            "SELECT * FROM users WHERE username = ?",
            username
        )
        em = db.execute(
            "SELECT * FROM users WHERE email = ?",
            email
        )

        if len(ro) != 0:
            return apology("username already exists", 400)
        if len(em) != 0:
            return apology("email already exists", 400)

        db.execute(
            "INSERT INTO users (username, password_hash ,email , role) VALUES (?, ? ,?,?)",
            username,
            password , email,"user"
        )

        ri = db.execute(
            "SELECT id FROM users WHERE username = ?",
            username
        )
        session["user_id"] = ri[0]["id"]

        return redirect("/")

    else:
        return render_template("register.html")


@app.route("/")
@login_required
def index():

    followed = db.execute(
        "SELECT id, name, city, address "
        "FROM mosques "
        "WHERE id IN (SELECT mosque_id FROM followers WHERE user_id = ?)",
        session["user_id"]
    )
    today = date.today().isoformat()

    for mosque in followed:
        times = db.execute(
            "SELECT * FROM prayer_times WHERE mosque_id = ? AND prayer_date = ?",
            mosque["id"], today
        )
        mosque["times"] = times[0] if times else None

        next_name, next_time = get_next_prayer(mosque["times"])
        mosque["next_prayer_name"] = next_name
        mosque["next_prayer_time"] = next_time

    admins = db.execute(
        "SELECT id, name, city, address "
        "FROM mosques "
        "WHERE admin_id = ?",
        session["user_id"]
            )
    return render_template(
        "index.html",
        followed=followed,
        admins=admins,today = today
    )

@app.route("/announcements", methods=["GET", "POST"])
@login_required
def announcement():


    user = db.execute(
        "SELECT role FROM users WHERE id = ?",
        session["user_id"]
    )

    is_admin = user[0]["role"] == "admin"

    # -----------------------------
    # Admin publishes announcement
    # -----------------------------
    if request.method == "POST":

        if not is_admin:
            return apology("Admins only", 403)

        else:

            title = request.form.get("title")
            content = request.form.get("content")

            if not title:
                return apology("Must provide title")

            elif not content:
                return apology("Must provide announcement")

            else:

                mosque = db.execute(
                    "SELECT id FROM mosques WHERE admin_id = ?",
                    session["user_id"]
                )

                if len(mosque) != 1:
                    return apology("No mosque assigned")

                else:

                    db.execute(
                        """
                        INSERT INTO announcements
                        (mosque_id, title, content)
                        VALUES (?, ?, ?)
                        """,
                        mosque[0]["id"],
                        title,
                        content
                    )

                    flash("Announcement published successfully.")

                    return redirect("/announcements")

    # -----------------------------
    # Display announcements
    # -----------------------------
    else:

            ann = db.execute(
                """
                SELECT announcements.*, mosques.name
                FROM announcements
                JOIN mosques
                ON announcements.mosque_id = mosques.id
                WHERE announcements.mosque_id IN
                (
                    SELECT mosque_id
                    FROM followers
                    WHERE user_id = ?
                )
                ORDER BY announcements.created_at DESC
                """,
                session["user_id"]
            )

    return render_template(
        "announcements.html",
        ann=ann,
        is_admin=is_admin
    )
@app.route("/search", methods=["GET", "POST"])
@login_required
def search():

    mosques = []

    if request.method == "POST":
        query = request.form.get("query")

        if not query:
            return apology("must provide a search term", 400)

        mosques = db.execute(
            """
            SELECT id, name, city, address
            FROM mosques
            WHERE name LIKE ? OR city LIKE ?
            """,
            f"%{query}%", f"%{query}%"
        )
        followed = db.execute(
            "SELECT mosque_id FROM followers WHERE user_id = ?",
            session["user_id"]
        )

        followed_ids = {row["mosque_id"] for row in followed}

        for mosque in mosques:
            mosque["is_following"] = mosque["id"] in followed_ids

    return render_template("search.html", mosques=mosques)

@app.route("/follow/<int:mosque_id>", methods=["POST"])
@login_required
def follow(mosque_id):
# mosque_id here comes from the URL itself. If a user visits /mosque/3,
# Flask automatically extracts 3 and puts it into the route function's mosque_id variable.
    try:
        db.execute(
            "INSERT INTO followers (user_id, mosque_id) VALUES (?, ?)",
            session["user_id"], mosque_id
        )
    except Exception:
        pass  # already following, ignore duplicate

    flash("Mosque followed!")
    return redirect("/")

@app.route("/mosque/<int:mosque_id>/claim", methods=["GET", "POST"])
@login_required
def claim_mosque(mosque_id):

    # Make sure mosque exists
    mosque = db.execute(
        "SELECT * FROM mosques WHERE id = ?",
        mosque_id
    )

    if len(mosque) != 1:
        return apology("mosque not found", 404)

    mosque = mosque[0]

    # Already claimed?
    if mosque["admin_id"] is not None:
        return apology("This mosque already has an administrator", 400)

    # Current logged in user
    user = db.execute(
        "SELECT * FROM users WHERE id = ?",
        session["user_id"]
    )[0]
    already_admin = db.execute(
            "SELECT id FROM mosques WHERE admin_id = ?",
            session["user_id"]
                    )

    if len(already_admin) != 0:


        return apology("you already administer a mosque", 400)

    if request.method == "POST":

        phone = request.form.get("phone")

        if not phone:
            return apology("must provide phone number", 400)

        # Save phone number (optional)
        db.execute(
            "UPDATE users SET phone = ? WHERE id = ?",
            phone,
            session["user_id"]
        )

        # Make current user admin
        db.execute(
            "UPDATE users SET role = 'admin' WHERE id = ?",
            session["user_id"]
        )

        # Link mosque to current user
        db.execute(
            "UPDATE mosques SET admin_id = ? WHERE id = ?",
            session["user_id"],
            mosque_id
        )

        flash("Congratulations! You are now the administrator of this mosque.")

        return redirect(f"/mosque/{mosque_id}")

    return render_template(
        "claim_mosque.html",
        mosque=mosque,
        user=user
    )


@app.route("/mosque/<int:mosque_id>")
@login_required
def mosque_detail(mosque_id):

    mosque = db.execute(
                """
                SELECT mosques.*, users.username AS admin_name
                FROM mosques
                LEFT JOIN users
                ON mosques.admin_id = users.id
                WHERE mosques.id = ?
                """,
                mosque_id
            )

    if len(mosque) != 1:
        return apology("mosque not found", 404)

    mosque = mosque[0]

    # Fetch (or reuse) today's prayer times
    fetch_and_store_prayer_times(mosque_id, mosque["city"])

    today = date.today().isoformat()

    times = db.execute(
        "SELECT * FROM prayer_times WHERE mosque_id = ? AND prayer_date = ?",
        mosque_id, today
    )

    # Is the current user already following this mosque?
    following = db.execute(
        "SELECT id FROM followers WHERE user_id = ? AND mosque_id = ?",
        session["user_id"], mosque_id
    )

    is_following = len(following) > 0
    is_admin_of_this = mosque["admin_id"] == session["user_id"]

    return render_template(
        "mosque.html",
        mosque=mosque,
        times=times[0] if times else None,
        is_following=is_following,
        is_admin_of_this=is_admin_of_this
    )

@app.route("/mosque/<int:mosque_id>/manage", methods=["GET", "POST"])
@login_required
def manage_mosque(mosque_id):

    mosque = db.execute("SELECT * FROM mosques WHERE id = ?", mosque_id)

    if len(mosque) != 1:
        return apology("mosque not found", 404)

    mosque = mosque[0]

    # Ownership check — only THIS mosque's admin can manage it
    if mosque["admin_id"] != session["user_id"]:
        return apology("you are not the admin of this mosque", 403)

    today = date.today().isoformat()

    if request.method == "POST":

        fajr = request.form.get("fajr")
        sunrise = request.form.get("sunrise")
        dhuhr = request.form.get("dhuhr")
        asr = request.form.get("asr")
        maghrib = request.form.get("maghrib")
        isha = request.form.get("isha")

        if not all([fajr, sunrise, dhuhr, asr, maghrib, isha]):
            return apology("all prayer times are required", 400)

        # Make sure a row exists for today first
        existing = db.execute(
            "SELECT id FROM prayer_times WHERE mosque_id = ? AND prayer_date = ?",
            mosque_id, today
        )

        if len(existing) == 0:
            # No row yet (rare, but just in case) — insert fresh
            db.execute(
                """
                INSERT INTO prayer_times
                (mosque_id, prayer_date, fajr, sunrise, dhuhr, asr, maghrib, isha, source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                mosque_id, today, fajr, sunrise, dhuhr, asr, maghrib, isha, "override"
            )
        else:
            # Row exists — update it and mark as override
            db.execute(
                """
                UPDATE prayer_times
                SET fajr = ?, sunrise = ?, dhuhr = ?, asr = ?, maghrib = ?, isha = ?, source = 'override'
                WHERE mosque_id = ? AND prayer_date = ?
                """,
                fajr, sunrise, dhuhr, asr, maghrib, isha, mosque_id, today
            )

        flash("Prayer times updated successfully.")
        return redirect(f"/mosque/{mosque_id}")

    else:
        # GET — show current times pre-filled in the form
        times = db.execute(
            "SELECT * FROM prayer_times WHERE mosque_id = ? AND prayer_date = ?",
            mosque_id, today
        )

        return render_template(
            "manage_mosque.html",
            mosque=mosque,
            times=times[0] if times else None
        )

@app.route("/unfollow/<int:mosque_id>", methods=["POST"])
@login_required
def unfollow(mosque_id):

    db.execute(
        "DELETE FROM followers WHERE user_id = ? AND mosque_id = ?",
        session["user_id"],
        mosque_id
    )

    flash("Mosque unfollowed.")

    return redirect(f"/mosque/{mosque_id}")

@app.route("/add_mosque", methods=["GET", "POST"])
@login_required
def add_mosque():

    if request.method == "POST":

        name = request.form.get("name")
        city = request.form.get("city")
        address = request.form.get("address")

        if not name:
            return apology("must provide mosque name", 400)


        if not city:
            return apology("must provide city", 400)

        if not address:
            return apology("must provide address", 400)

        # Prevent duplicate mosques
        existing = db.execute(
            """
            SELECT *
            FROM mosques
            WHERE LOWER(name)=LOWER(?)
            AND LOWER(city)=LOWER(?)
            AND LOWER(address)=LOWER(?)
            """,
            name,
            city,
            address
        )

        if len(existing) != 0:
            return apology("mosque already exists", 400)

        db.execute(
            """
            INSERT INTO mosques
            (name, city, address)
            VALUES (?, ?, ?)
            """,
            name,
            city,
            address
        )

        flash("Mosque added successfully!")

        return redirect("/search")

    else:
        return render_template("add_mosque.html")
