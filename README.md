# وقتِ نماز | Waqt-e-Namaz
### 🕌 Your Mosque's Prayer Times, Announcements & Community, All in One Place

#### Video Demo: [https://youtu.be/srVAiQLQXQ4](https://youtu.be/srVAiQLQXQ4)

## Description

MosqueConnect /وقتِ نماز is a web application developed as my final project for Harvard University's CS50x: Introduction to Computer Science.

The purpose of this project is to help Muslims easily access prayer times for their local mosques while allowing mosque administrators to manage and publish accurate prayer schedules and announcements.

Many existing prayer applications provide city-wide prayer times, but individual mosques often follow slightly different schedules depending on their local administration. MosqueConnect aims to solve this problem by allowing users to follow their preferred mosques and receive mosque-specific prayer times, with the ability for mosque administrators to correct or override those times when needed.

The application is built using Flask, SQLite, Bootstrap, JavaScript, HTML, CSS, and the Aladhan Prayer Times API.

---

## Screenshots

### Sign up & log in

Secure registration and login with hashed passwords and server-side sessions.

![Login and registration pages](screenshots/combined-auth.png)

### Dashboard

Followed mosques with their next upcoming prayer, plus the mosques the user manages.

![User dashboard](screenshots/combined-dashboard.png)

### Search, mosque pages & adding mosques

Find mosques by name or city, view today's prayer times, and add a mosque that isn't listed yet.

![Search, mosque page and add mosque](screenshots/combined-explore.png)

### Mosque admin tools

Claim an unclaimed mosque, override prayer times for special days, and publish announcements to followers.

![Claim mosque, override prayer times and announcements](screenshots/combined-admin.png)

> Screenshots use sample prayer times for demonstration.

---

## How to Run

1. Install dependencies:

```
pip install -r requirements.txt
```

2. Run the Flask application:

```
flask run
```

3. Open the URL shown in the terminal (typically `http://127.0.0.1:5000`) in a browser.

The database (`database.db`) is already populated with a set of mosques from Srinagar and Ganderbal. New users can register, search for these mosques, follow them, and — if a mosque has no administrator yet — claim it to manage its prayer times and announcements.

---

# Features

## User Authentication

Users can register and log into the website securely.

Passwords are never stored in plain text. Instead, Werkzeug's password hashing functions are used to securely hash every password before storing it in the database.

Sessions are managed using Flask-Session so that users remain logged in while navigating the website.

---

## Dashboard

After logging in, users are redirected to their dashboard.

The dashboard displays:

- Mosques the user currently follows
- The next upcoming prayer for each followed mosque
- Mosques managed by the user (if the user is an administrator of any mosque)

Each mosque card provides quick access to the full mosque page.

---

## Searching Mosques

Users can search for mosques by entering the mosque name or city.

Search results display:

- Mosque name
- City
- Address

From the results, users can visit a mosque's page or follow it directly.

---

## Following Mosques

Users can follow any mosque available in the database, and unfollow it at any time from the mosque's page.

Followed mosques appear automatically on the user's dashboard, along with their next prayer time.

This relationship is stored inside a separate `followers` table, allowing many users to follow the same mosque without duplicating mosque information, and preventing a user from following the same mosque twice.

---

## Prayer Times

Prayer times are retrieved using the Aladhan Prayer Times API, based on the mosque's city.

Whenever a mosque page is opened, MosqueConnect checks whether today's prayer times have already been fetched and stored. If not, it requests them from the API and saves them locally, avoiding repeated calls to the API for the same day.

If a mosque administrator has manually overridden today's prayer times, those locally stored values take priority over the original API results, and are clearly marked in the database using a `source` column (`"api"` vs `"override"`).

Aladhan Prayer Times API: [https://aladhan.com/prayer-times-api](https://aladhan.com/prayer-times-api)

---

## Next Prayer Calculation

The application automatically determines the next upcoming prayer for a mosque by comparing the current system time against today's stored prayer schedule.

This logic is implemented as a helper function (`get_next_prayer`) so it can be reused wherever "next prayer" information is needed, currently on the dashboard.

---

## Mosque Administrators

A normal user can claim any mosque that does not yet have an administrator.

Claiming a mosque:

- Prompts the already-logged-in user to confirm their phone number
- Updates that user's role to `"admin"`
- Sets the mosque's `admin_id` to that user's account
- Grants that user access to administrator-only features for that specific mosque

No separate administrator account is created — claiming simply promotes the user's existing account. Only one administrator may manage a given mosque. Authorization for mosque-specific actions (such as overriding prayer times) is checked by comparing the mosque's `admin_id` directly against the logged-in user's session — not just by checking whether the user holds an "admin" role in general. This ensures an administrator of one mosque cannot edit a different mosque they don't own.

---

## Prayer Time Overrides

Mosque administrators can add or override today's prayer times for their mosque.

If no prayer time row exists yet for today (for example, if the API hasn't been called yet), submitting the form creates one. If a row already exists, submitting the form updates it and marks it as an override.

This allows mosques to publish accurate or special timings for occasions such as Ramadan, Eid, or Jumu'ah.

---

## Announcements

Administrators can publish announcements for the mosque they manage.

Followers automatically see announcements from the mosques they follow on the Announcements page.

This allows mosques to notify worshippers about:

- Ramadan schedules
- Eid prayers
- Community events
- Friday (Jumu'ah) announcements
- Emergency notices

---

## Adding New Mosques

Registered users can contribute by adding a new mosque that isn't yet in the database.

Users provide:

- Mosque name
- City
- Street address

Duplicate entries are prevented by checking (case-insensitively) whether a mosque with the same name, city, and address already exists.

New mosques initially have no administrator and may later be claimed by a verified user.

---

# Database Design

The project uses SQLite.

The primary tables include:

## users

Stores:

- id
- username
- email
- password hash
- phone number
- role (`"user"` or `"admin"`)
- created_at

---

## mosques

Stores:

- id
- name
- city
- address
- admin_id (nullable — NULL until a mosque is claimed)

---

## followers

Represents the many-to-many relationship between users and mosques.

Each row connects:

- user_id
- mosque_id

A unique constraint on `(user_id, mosque_id)` prevents a user from following the same mosque more than once.

---

## prayer_times

Stores one row per mosque, per day, containing:

- fajr, sunrise, dhuhr, asr, maghrib, isha
- source (`"api"` or `"override"`) — indicates whether the values came from the Aladhan API or were manually set by the mosque administrator

---

## announcements

Stores announcements created by mosque administrators, linked to the mosque that posted them.

---

# Project Structure

```
project/

app.py
helpers.py
database.db
requirements.txt
README.md

/templates
    layout.html
    index.html
    login.html
    register.html
    search.html
    mosque.html
    claim_mosque.html
    manage_mosque.html
    announcements.html
    add_mosque.html
    apology.html

/static
    styles.css
    script.js

/screenshots
    combined-*.png
```

---

# Design Decisions

One of the most important design decisions was separating regular users from mosque administrators without creating a completely separate account system. Every administrator is first a normal registered user; the moment they claim an unclaimed mosque, that same account is promoted by setting its `role` to `"admin"` and linking it to the mosque via `admin_id` on the `mosques` table. No duplicate or separate account is ever created — this keeps authentication logic simple and consistent across both roles.

A second important decision was authorizing mosque-specific actions (like prayer time overrides) by directly comparing `mosque.admin_id` to the logged-in user's session, rather than only checking whether the user's role is `"admin"`. Without this check, any mosque administrator could potentially edit a different mosque's data simply by changing the mosque ID in the URL. This ownership check closes that gap.

A many-to-many relationship between users and mosques, implemented through the `followers` table, allows any number of users to follow the same mosque while keeping mosque data stored only once.

Prayer times are fetched from the Aladhan API on demand — the first time a mosque's page is visited on a given day — rather than being fetched proactively for every mosque every day. This avoids unnecessary API calls while still keeping data current. Administrator overrides are stored permanently for that day and take priority over API values whenever both exist.

Bootstrap was used for responsiveness, so the site works well on both desktop and mobile. Font Awesome icons and custom CSS were added to improve visual clarity.

---

# Technologies Used

- Python
- Flask
- SQLite
- HTML5
- CSS3
- Bootstrap 5
- JavaScript
- Jinja2
- CS50 SQL Library
- Flask-Session
- Werkzeug Security
- Aladhan Prayer Times API

---

# Future Improvements

Possible future improvements include:

- Administrator approval requests instead of instant claiming
- Support for multiple administrators per mosque
- User profile page
- Mosque images
- Email or push notifications for upcoming prayers
- Live countdown timer to the next prayer
- Location-based ("nearest mosque") search using GPS
- Support for multiple languages

---

# Acknowledgements

This project was developed as the final project for Harvard University's CS50x: Introduction to Computer Science.

Prayer times are provided using the Aladhan Prayer Times API.

The frontend is built with Bootstrap and Font Awesome.

---

Developed by **Aatif Wani**

CS50x Final Project — 2026
