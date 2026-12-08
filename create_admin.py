import os
from getpass import getpass
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import User

app = create_app()


def create_administrator():
    with app.app_context():

        print("=== CREATE ADMINISTRATOR ACCOUNT ===")

        # Read credentials from environment variables
        username = os.environ.get("ADMIN_USERNAME", "").strip()
        password = os.environ.get("ADMIN_PASSWORD", "")

        # Detect Render deployment
        is_render = os.environ.get("RENDER") == "true"

        # Manual input for local development
        if not is_render:
            if not username:
                username = input(
                    "Enter administrator username: "
                ).strip()

            if not password:
                password = getpass(
                    "Enter administrator password: "
                )

                confirm_password = getpass(
                    "Confirm password: "
                )

                if password != confirm_password:
                    print("Passwords do not match.")
                    return False

        # Validate credentials
        if not username:
            print("Username cannot be empty.")
            return False

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return False

        # Check existing account
        existing_admin = User.query.filter_by(
            username=username
        ).first()

        if existing_admin:

            if existing_admin.role != "Administrator":
                print("Username belongs to a non-administrator account.")
                return False

            # Update administrator password on Render
            if is_render:
                existing_admin.password_hash = (
                    generate_password_hash(password)
                )

                db.session.commit()

                print("Administrator account updated successfully!")
            else:
                print("This username already exists.")

            return True

        # Create new administrator
        admin = User(
            username=username,
            password_hash=generate_password_hash(password),
            role="Administrator"
        )

        db.session.add(admin)
        db.session.commit()

        print("Administrator account created successfully!")

        return True


if __name__ == "__main__":
    if not create_administrator():
        raise SystemExit(1)