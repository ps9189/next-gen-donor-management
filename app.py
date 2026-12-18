from chatbot_routes import chatbot_bp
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
from matching import find_matching_donors
from admin import create_admin_blueprint
from datetime import datetime, timezone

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

db.init_app(app)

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

URGENCY_LEVELS = [
    "Normal", "Urgent", "Critical"
]


# Blood request database model

class BloodRequest(db.Model):

    __tablename__ = "blood_requests"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    requester_id = db.Column(
        db.Integer,
        nullable=False,
        index=True
    )

    patient_name = db.Column(
        db.String(100),
        nullable=False
    )

    blood_group = db.Column(
        db.String(5),
        nullable=False
    )

    units = db.Column(
        db.Integer,
        nullable=False
    )

    hospital = db.Column(
        db.String(150),
        nullable=False
    )

    city = db.Column(
        db.String(100),
        nullable=False
    )

    urgency = db.Column(
        db.String(20),
        nullable=False
    )

    notes = db.Column(
        db.String(500),
        default=""
    )

    status = db.Column(
        db.String(20),
        default="Pending",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )


# User session loader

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

    submitted_token = request.form.get(
        "csrf_token", ""
    )

    if not token or not secrets.compare_digest(
        token.encode(),
        submitted_token.encode()
    ):

        abort(400)


# Register administrator module

app.register_blueprint(
    create_admin_blueprint(
        BloodRequest,
        get_csrf_token,
        validate_csrf
    )
)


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

        email = request.form.get(
            "email", ""
        ).strip().lower()

        role = request.form.get("role", "")

        blood_group = request.form.get(
            "blood_group", ""
        )

        city = request.form.get("city", "").strip()

        password = request.form.get("password", "")

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        consent = request.form.get("consent")

        if not name or not email or not city:

            flash(
                "Please fill all required fields.",
                "error"
            )

            return redirect(url_for("register"))

        if len(name) > 100 or len(city) > 100:

            flash("Name or city is too long.", "error")

            return redirect(url_for("register"))

        if len(email) > 150 or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        ):

            flash("Enter a valid email address.", "error")

            return redirect(url_for("register"))

        # Public users cannot register as administrators

        if role not in ["donor", "recipient"]:

            flash("Please select a valid role.", "error")

            return redirect(url_for("register"))

        if blood_group not in BLOOD_GROUPS:

            flash(
                "Please select a valid blood group.",
                "error"
            )

            return redirect(url_for("register"))

        if not 8 <= len(password) <= 128:

            flash(
                "Password must contain 8 to 128 characters.",
                "error"
            )

            return redirect(url_for("register"))

        if password != confirm_password:

            flash("Passwords do not match.", "error")

            return redirect(url_for("register"))

        if consent != "yes":

            flash(
                "Please accept the demonstration notice.",
                "error"
            )

            return redirect(url_for("register"))

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:

            flash(
                "This email is already registered.",
                "error"
            )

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

            flash(
                "Unable to register this account.",
                "error"
            )

            return redirect(url_for("register"))

        flash(
            "Account created successfully! Please log in.",
            "success"
        )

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

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        if not email or not password:

            flash(
                "Please enter email and password.",
                "error"
            )

            return redirect(url_for("login"))

        if len(email) > 150 or len(password) > 128:

            flash("Invalid email or password.", "error")

            return redirect(url_for("login"))

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(
            user.password,
            password
        ):

            session.clear()

            login_user(user)

            flash(
                "Login successful. Welcome to LifeLink!",
                "success"
            )

            if user.role == "admin":

                return redirect(
                    url_for("admin.dashboard")
                )

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

        return redirect(url_for("login"))

    return render_template(
        "login.html",
        csrf_token=get_csrf_token()
    )


# User dashboard

@app.route("/dashboard")
@login_required
def dashboard():

    if current_user.role == "admin":

        return redirect(url_for("admin.dashboard"))

    if current_user.role == "recipient":

        total_requests = BloodRequest.query.filter_by(
            requester_id=current_user.id
        ).count()

        pending_requests = BloodRequest.query.filter_by(
            requester_id=current_user.id,
            status="Pending"
        ).count()

    elif current_user.role == "donor":

        total_requests = BloodRequest.query.filter_by(
            status="Pending"
        ).count()

        pending_requests = BloodRequest.query.filter_by(
            status="Pending",
            blood_group=current_user.blood_group
        ).count()

    else:

        abort(403)

    available_donors = User.query.filter_by(
        role="donor",
        available=True
    ).count()

    return render_template(
        "dashboard.html",
        user=current_user,
        total_requests=total_requests,
        pending_requests=pending_requests,
        available_donors=available_donors,
        csrf_token=get_csrf_token()
    )


# Profile management

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    if current_user.role not in [
        "donor", "recipient"
    ]:

        abort(403)

    if request.method == "POST":

        validate_csrf()

        name = request.form.get("name", "").strip()

        city = request.form.get("city", "").strip()

        blood_group = request.form.get(
            "blood_group", ""
        )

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


# Donor availability

@app.route("/availability", methods=["POST"])
@login_required
def update_availability():

    validate_csrf()

    if current_user.role != "donor":

        abort(403)

    status = request.form.get("available")

    if status not in ["yes", "no"]:

        abort(400)

    if (
        status == "yes"
        and current_user.blood_group not in BLOOD_GROUPS[:-1]
    ):

        flash(
            "Update your blood group before enabling availability.",
            "error"
        )

        return redirect(url_for("dashboard"))

    current_user.available = status == "yes"

    db.session.commit()

    if current_user.available:

        flash(
            "Your availability is now enabled.",
            "success"
        )

    else:

        flash(
            "Your availability is now disabled.",
            "success"
        )

    return redirect(url_for("dashboard"))


# Create blood request

@app.route("/create-request", methods=["GET", "POST"])
@login_required
def create_request():

    if current_user.role != "recipient":

        abort(403)

    if request.method == "POST":

        validate_csrf()

        patient_name = request.form.get(
            "patient_name", ""
        ).strip()

        blood_group = request.form.get(
            "blood_group", ""
        )

        units_text = request.form.get("units", "")

        hospital = request.form.get(
            "hospital", ""
        ).strip()

        city = request.form.get("city", "").strip()

        urgency = request.form.get("urgency", "")

        notes = request.form.get("notes", "").strip()

        consent = request.form.get("consent")

        if not patient_name or not hospital or not city:

            flash(
                "Please fill all required fields.",
                "error"
            )

            return redirect(url_for("create_request"))

        if (
            len(patient_name) > 100
            or len(hospital) > 150
            or len(city) > 100
            or len(notes) > 500
        ):

            flash(
                "One or more fields are too long.",
                "error"
            )

            return redirect(url_for("create_request"))

        if blood_group not in BLOOD_GROUPS[:-1]:

            flash("Select a valid blood group.", "error")

            return redirect(url_for("create_request"))

        try:

            units = int(units_text)

        except ValueError:

            flash(
                "Enter a valid number of units.",
                "error"
            )

            return redirect(url_for("create_request"))

        if not 1 <= units <= 20:

            flash(
                "Enter between 1 and 20 demo units.",
                "error"
            )

            return redirect(url_for("create_request"))

        if urgency not in URGENCY_LEVELS:

            flash("Select a valid urgency level.", "error")

            return redirect(url_for("create_request"))

        if consent != "yes":

            flash(
                "Please confirm fictional data usage.",
                "error"
            )

            return redirect(url_for("create_request"))

        new_request = BloodRequest(
            requester_id=current_user.id,
            patient_name=patient_name,
            blood_group=blood_group,
            units=units,
            hospital=hospital,
            city=city,
            urgency=urgency,
            notes=notes,
            status="Pending"
        )

        try:

            db.session.add(new_request)
            db.session.commit()

        except IntegrityError:

            db.session.rollback()

            flash(
                "Unable to create blood request.",
                "error"
            )

            return redirect(url_for("create_request"))

        flash(
            "Blood request created successfully!",
            "success"
        )

        return redirect(url_for("blood_requests"))

    return render_template(
        "create_request.html",
        user=current_user,
        blood_groups=BLOOD_GROUPS[:-1],
        urgency_levels=URGENCY_LEVELS,
        csrf_token=get_csrf_token()
    )


# View blood requests

@app.route("/blood-requests")
@login_required
def blood_requests():

    if current_user.role == "recipient":

        requests_list = BloodRequest.query.filter_by(
            requester_id=current_user.id
        ).order_by(
            BloodRequest.created_at.desc()
        ).all()

    elif current_user.role == "donor":

        requests_list = BloodRequest.query.filter_by(
            status="Pending"
        ).order_by(
            BloodRequest.created_at.desc()
        ).all()

    else:

        abort(403)

    return render_template(
        "blood_requests.html",
        user=current_user,
        requests_list=requests_list,
        csrf_token=get_csrf_token()
    )


# Cancel blood request

@app.route(
    "/cancel-request/<int:request_id>",
    methods=["POST"]
)
@login_required
def cancel_request(request_id):

    validate_csrf()

    if current_user.role != "recipient":

        abort(403)

    blood_request = db.session.get(
        BloodRequest,
        request_id
    )

    if blood_request is None:

        abort(404)

    if blood_request.requester_id != current_user.id:

        abort(403)

    if blood_request.status != "Pending":

        flash(
            "This request cannot be cancelled.",
            "error"
        )

        return redirect(url_for("blood_requests"))

    blood_request.status = "Cancelled"

    db.session.commit()

    flash(
        "Blood request cancelled successfully.",
        "success"
    )

    return redirect(url_for("blood_requests"))


# Smart donor matching

@app.route("/find-donors", methods=["GET", "POST"])
@login_required
def find_donors():

    if current_user.role != "recipient":

        abort(403)

    results = []

    searched = False

    selected_group = (
        current_user.blood_group
        if current_user.blood_group in BLOOD_GROUPS[:-1]
        else ""
    )

    selected_city = current_user.city or ""

    same_city_only = False

    if request.method == "POST":

        validate_csrf()

        selected_group = request.form.get(
            "blood_group", ""
        )

        selected_city = request.form.get(
            "city", ""
        ).strip()

        same_city_only = (
            request.form.get("same_city_only") == "yes"
        )

        if selected_group not in BLOOD_GROUPS[:-1]:

            flash(
                "Please select a valid blood group.",
                "error"
            )

            return redirect(url_for("find_donors"))

        if not selected_city or len(selected_city) > 100:

            flash("Please enter a valid city.", "error")

            return redirect(url_for("find_donors"))

        results = find_matching_donors(
            selected_group,
            selected_city,
            same_city_only
        )

        searched = True

    return render_template(
        "find_donors.html",
        user=current_user,
        blood_groups=BLOOD_GROUPS[:-1],
        selected_group=selected_group,
        selected_city=selected_city,
        same_city_only=same_city_only,
        results=results,
        searched=searched,
        csrf_token=get_csrf_token()
    )


# Logout

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    validate_csrf()

    logout_user()

    session.clear()

    flash(
        "You have logged out successfully.",
        "success"
    )

    return redirect(url_for("login"))


# Server status

@app.route("/api/health")
def health():

    return jsonify({"status": "online"})


# Create database tables

with app.app_context():

    db.create_all()


# Register chatbot module (Phase 11)

app.register_blueprint(chatbot_bp)


# Run application

if __name__ == "__main__":

    app.run(debug=True)