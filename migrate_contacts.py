from app import create_app, db
from sqlalchemy import inspect, text

app = create_app()

with app.app_context():

    for table in ["households", "residents"]:

        inspector = inspect(db.engine)

        columns = {
            column["name"]
            for column in inspector.get_columns(table)
        }

        if "email" not in columns:

            db.session.execute(text(
                f"ALTER TABLE {table} "
                "ADD COLUMN email VARCHAR(254)"
            ))

            print(f"Email added to {table}")

        if "contact_number" not in columns:

            db.session.execute(text(
                f"ALTER TABLE {table} "
                "ADD COLUMN contact_number VARCHAR(20)"
            ))

            print(f"Contact number added to {table}")

    db.session.commit()

    print("Database migration completed.")