import os

from app import app
from models import db, User
from werkzeug.security import generate_password_hash


def setup_deployment():

    with app.app_context():

        db.create_all()

        email = os.environ.get(
            "ADMIN_EMAIL", ""
        ).strip().lower()

        password = os.environ.get(
            "ADMIN_PASSWORD", ""
        )

        if not email or len(password) < 16:

            raise RuntimeError(
                "Configure ADMIN_EMAIL and a strong "
                "ADMIN_PASSWORD of at least 16 characters."
            )

        existing_admin = User.query.filter_by(
            email=email
        ).first()

        if existing_admin:

            if existing_admin.role != "admin":

                raise RuntimeError(
                    "Email belongs to a non-admin account."
                )

            print("Administrator already exists.")

            return

        admin = User(
            name="LifeLink Admin",
            email=email,
            password=generate_password_hash(password),
            role="admin",
            blood_group="Unknown",
            city="Chennai",
            available=False
        )

        db.session.add(admin)
        db.session.commit()

        print("Administrator created successfully.")


if __name__ == "__main__":

    setup_deployment()