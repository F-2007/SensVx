"""
Database initialization script
Run this once to create the database and tables
"""
from app import app
from models import db

with app.app_context():
    # Create all tables
    db.create_all()
    print("[INFO] Database initialized successfully!")
    print("[INFO] Tables created:")
    print("  - inspections")
    print("  - detections")
    print("  - media_files")
    print("  - reports")
    print("  - feedback")

