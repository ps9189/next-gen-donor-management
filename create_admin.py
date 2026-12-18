from app import app
from models import db, User
from werkzeug.security import generate_password_hash
from getpass import getpass
from sqlalchemy.exc import IntegrityError
import re


def create_admin():

    print("\n================================")
    print(" LifeLink Administrator Setup")
    print("================================\n")

    name = input("Enter admin name: ").strip()

    email = input(
        "Enter admin email: "
    ).strip().lower()

    password = getpass("Enter admin password: ")

    confirm_password = getpass(
        "Confirm admin password: "
    )

    if not name or len(name) > 100:

        print("Invalid administrator name.")
        return

    if len(email) > 150 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):

        print("Invalid email address.")
        return

    if not 12 <= len(password) <= 128:

        print(
            "Password must contain 12 to 128 characters."
        )
        return

    if password != confirm_password:

        print("Passwords do not match.")
        return

    with app.app_context():

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:

            print("This email is already registered.")
            return

        admin_user = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role="admin",
            blood_group="Unknown",
            city="Administration",
            available=False
        )

        try:

            db.session.add(admin_user)
            db.session.commit()

        except IntegrityError:

            db.session.rollback()

            print("Unable to create administrator.")
            return

        print("\nAdministrator created successfully!")
        print("Admin Email:", email)
        print("You can now log in using LifeLink.")


if __name__ == "__main__":

    create_admin()