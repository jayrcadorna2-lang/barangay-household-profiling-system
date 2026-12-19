
import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv


load_dotenv()

db = SQLAlchemy()


def create_app(test_config=None):

    app = Flask(__name__)

    # ==========================================
    # CREATE INSTANCE FOLDER
    # ==========================================

    os.makedirs(app.instance_path, exist_ok=True)

    # ==========================================
    # APPLICATION CONFIGURATION
    # ==========================================

    app.config["SECRET_KEY"] = (
        (test_config or {}).get("SECRET_KEY")
        or os.environ["SECRET_KEY"]
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "sqlite:///barangay.db"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    app.config["MAX_CONTENT_LENGTH"] = (
        100 * 1024 * 1024
    )

    # ==========================================
    # EMAIL API CONFIGURATION
    # ==========================================

    app.config["RESEND_API_KEY"] = os.getenv(
        "RESEND_API_KEY",
        ""
    )

    app.config["RESEND_FROM_EMAIL"] = os.getenv(
        "RESEND_FROM_EMAIL",
        "Barangay Libsong East <onboarding@resend.dev>"
    )

    app.config["EMAIL_TEST_MODE"] = (
        os.getenv("EMAIL_TEST_MODE", "true")
        .strip()
        .lower() != "false"
    )

    app.config["EMAIL_TEST_RECIPIENT"] = os.getenv(
        "EMAIL_TEST_RECIPIENT",
        ""
    )

    # ==========================================
    # TEST CONFIGURATION
    # ==========================================

    if test_config:
        app.config.update(test_config)

    # ==========================================
    # INITIALIZE DATABASE
    # ==========================================

    db.init_app(app)

    # ==========================================
    # IMPORT MODELS AND ROUTES
    # ==========================================

    from app import models
    from app.routes import main

    # ==========================================
    # REGISTER BLUEPRINT
    # ==========================================

    app.register_blueprint(main)

    # ==========================================
    # CREATE DATABASE TABLES
    # ==========================================

    with app.app_context():
        db.create_all()

    return app
