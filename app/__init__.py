
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

db = SQLAlchemy()


def create_app():
    app = Flask(__name__)

    # Create instance folder
    os.makedirs(app.instance_path, exist_ok=True)

    # Application configuration
    app.config["SECRET_KEY"] = "change-this-before-deployment"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///barangay.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Maximum uploaded backup size: 100 MB
    app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

    # Initialize database
    db.init_app(app)

    # Import models and routes
    from app import models
    from app.routes import main

    # Register blueprint
    app.register_blueprint(main)

    # Create database tables
    with app.app_context():
        db.create_all()

    return app
