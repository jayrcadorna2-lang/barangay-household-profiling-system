
from getpass import getpass
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    print("=== CREATE ADMINISTRATOR ACCOUNT ===")

    username = input("Enter administrator username: ").strip()

    if not username:
        print("Username cannot be empty.")
    elif User.query.filter_by(username=username).first():
        print("This username already exists.")
    else:
        password = getpass("Enter administrator password: ")
        confirm_password = getpass("Confirm password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
        elif password != confirm_password:
            print("Passwords do not match.")
        else:
            admin = User(
                username=username,
                password_hash=generate_password_hash(password),
                role="Administrator"
            )

            db.session.add(admin)
            db.session.commit()

            print("Administrator account created successfully!")
