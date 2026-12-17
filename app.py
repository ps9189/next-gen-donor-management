from flask import (
    Flask, render_template, jsonify,
    request, redirect, url_for, flash,
    session, abort
)

from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv
from models import db, User

import os
import secrets
import re

load_dotenv()

app = Flask(__name__)

# Application configuration

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is missing from .env")

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///lifelink.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Initialize database

db.init_app(app)

# Initialize login manager

login_manager = LoginManager()
login_manager.init_app(app)

login_manager.login_view = "login"
login_manager.login_message = "Please log in to continue."
login_manager.login_message_category = "error"

BLOOD_GROUPS = [
    "A+", "A-", "B+", "B-",
    "AB+", "AB-", "O+", "O-",
    "Unknown"
]


@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None


# CSRF protection

def get_csrf_token():

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


def validate_csrf():

    token = session.get("csrf_token")
    submitted_token = request.form.get("csrf_token", "")

    if not token or not secrets.compare_digest(
        token.encode(), submitted_token.encode()
    ):
        abort(400)


# Homepage

@app.route("/")
def home():
    return render_template("index.html")


# Registration

@app.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        validate_csrf()

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        role = request.form.get("role", "")
        blood_group = request.form.get("blood_group", "")
        city = request.form.get("city", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        consent = request.form.get("consent")

        if not name or not email or not city:
            flash("Please fill all required fields.", "error")
            return redirect(url_for("register"))

        if len(name) > 100 or len(city) > 100:
            flash("Name or city is too long.", "error")
            return redirect(url_for("register"))

        if len(email) > 150 or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):
            flash("Enter a valid email address.", "error")
            return redirect(url_for("register"))

        if role not in ["donor", "recipient"]:
            flash("Please select a valid role.", "error")
            return redirect(url_for("register"))

        if blood_group not in BLOOD_GROUPS:
            flash("Please select a valid blood group.", "error")
            return redirect(url_for("register"))

        if not 8 <= len(password) <= 128:
            flash("Password must contain 8 to 128 characters.", "error")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("register"))

        if consent != "yes":
            flash("Please accept the demonstration notice.", "error")
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("This email is already registered.", "error")
            return redirect(url_for("register"))

        new_user = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role=role,
            blood_group=blood_group,
            city=city,
            available=False
        )

        try:
            db.session.add(new_user)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            flash("Unable to register this account.", "error")
            return redirect(url_for("register"))

        flash("Account created successfully! Please log in.", "success")

        return redirect(url_for("login"))

    return render_template(
        "register.html",
        csrf_token=get_csrf_token()
    )


# Login

@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        validate_csrf()

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter email and password.", "error")
            return redirect(url_for("login"))

        if len(email) > 150 or len(password) > 128:
            flash("Invalid email or password.", "error")
            return redirect(url_for("login"))

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            session.clear()
            login_user(user)

            flash("Login successful. Welcome to LifeLink!", "success")

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

        return redirect(url_for("login"))

    return render_template(
        "login.html",
        csrf_token=get_csrf_token()
    )


# Dashboard

@app.route("/dashboard")
@login_required
def dashboard():

    return render_template(
        "dashboard.html",
        user=current_user,
        csrf_token=get_csrf_token()
    )


# Edit profile

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    if request.method == "POST":

        validate_csrf()

        name = request.form.get("name", "").strip()
        city = request.form.get("city", "").strip()
        blood_group = request.form.get("blood_group", "")

        if not name or not city:
            flash("Name and city are required.", "error")
            return redirect(url_for("profile"))

        if len(name) > 100 or len(city) > 100:
            flash("Name or city is too long.", "error")
            return redirect(url_for("profile"))

        if blood_group not in BLOOD_GROUPS:
            flash("Select a valid blood group.", "error")
            return redirect(url_for("profile"))

        current_user.name = name
        current_user.city = city
        current_user.blood_group = blood_group

        if blood_group == "Unknown":
            current_user.available = False

        try:
            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            flash("Unable to update profile.", "error")
            return redirect(url_for("profile"))

        flash("Profile updated successfully!", "success")

        return redirect(url_for("profile"))

    return render_template(
        "profile.html",
        user=current_user,
        blood_groups=BLOOD_GROUPS,
        csrf_token=get_csrf_token()
    )


# Update donor availability

@app.route("/availability", methods=["POST"])
@login_required
def update_availability():

    validate_csrf()

    if current_user.role != "donor":
        abort(403)

    status = request.form.get("available")

    if status not in ["yes", "no"]:
        abort(400)

    if status == "yes" and current_user.blood_group == "Unknown":
        flash(
            "Update your blood group before enabling availability.",
            "error"
        )
        return redirect(url_for("dashboard"))

    current_user.available = status == "yes"

    db.session.commit()

    if current_user.available:
        flash("Your availability is now enabled.", "success")
    else:
        flash("Your availability is now disabled.", "success")

    return redirect(url_for("dashboard"))


# Logout

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    validate_csrf()

    logout_user()
    session.clear()

    flash("You have logged out successfully.", "success")

    return redirect(url_for("login"))


# Server status

@app.route("/api/health")
def health():
    return jsonify({"status": "online"})


# Create database tables

with app.app_context():
    db.create_all()


# Run application

if __name__ == "__main__":
    app.run(debug=True)