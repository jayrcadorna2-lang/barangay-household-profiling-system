
import sqlite3

database_path = "instance/barangay.db"

connection = sqlite3.connect(database_path)
cursor = connection.cursor()

columns = [
    row[1] for row in cursor.execute("PRAGMA table_info(users)").fetchall()
]

if "is_active" not in columns:
    cursor.execute(
        "ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1"
    )
    print("User account status column added successfully.")
else:
    print("User account status column already exists.")

connection.commit()
connection.close()
