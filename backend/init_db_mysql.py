"""
MySQL Database Initialization Script for Cable Defect Detection System

This script initializes the MySQL database with all tables and seed data.
Run this after creating the MySQL database.
"""

from app import app, db
from models.user import User, UserRole
from models.cable import Cable
from models.defect_type import DefectType, DefectSeverityLevel
from models.inspection import Inspection
from models.detection import Detection
from models.media_file import MediaFile
from models.report import Report
from models.feedback import Feedback
from datetime import datetime

def init_database():
    """Initialize database tables"""
    print("[INFO] Creating database tables...")
    with app.app_context():
        # Drop all tables (fresh start)
        db.drop_all()
        print("[INFO] Dropped all existing tables")
        
        # Create all tables
        db.create_all()
        print("[INFO] Created all database tables")
        
        # Seed initial data
        seed_data()
        print("[INFO] Database initialization complete!")

def seed_data():
    """Seed initial reference data"""
    print("[INFO] Seeding initial data...")
    
    # Create default defect types
    defect_types = [
        DefectType(
            name='Patches',
            description='Surface patches or irregularities on cable insulation',
            default_severity=DefectSeverityLevel.MEDIUM,
            confidence_threshold=0.5,
            acceptable_per_meter=2,
            color_code='#FFA500',  # Orange
            is_active=True
        ),
        DefectType(
            name='Pitted_surface',
            description='Pitted or corroded surface on cable',
            default_severity=DefectSeverityLevel.CRITICAL,
            confidence_threshold=0.6,
            acceptable_per_meter=0,
            color_code='#FF0000',  # Red
            is_active=True
        ),
        DefectType(
            name='Scratch',
            description='Scratches or abrasions on cable surface',
            default_severity=DefectSeverityLevel.LOW,
            confidence_threshold=0.5,
            acceptable_per_meter=5,
            color_code='#FFFF00',  # Yellow
            is_active=True
        ),
        DefectType(
            name='Necking',
            description='Reduced diameter or necking defect',
            default_severity=DefectSeverityLevel.HIGH,
            confidence_threshold=0.7,
            acceptable_per_meter=0,
            color_code='#FF6600',  # Dark Orange
            is_active=True
        ),
        DefectType(
            name='Bulge',
            description='Increased diameter or bulging defect',
            default_severity=DefectSeverityLevel.HIGH,
            confidence_threshold=0.7,
            acceptable_per_meter=0,
            color_code='#FF3366',  # Pink
            is_active=True
        )
    ]
    
    for defect_type in defect_types:
        db.session.add(defect_type)
    
    print(f"[INFO] Created {len(defect_types)} defect types")
    
    # Create default admin user
    admin_user = User(
        username='admin',
        email='admin@elsewedy.edu.eg',
        full_name='System Administrator',
        role=UserRole.ADMIN,
        is_active=True
    )
    db.session.add(admin_user)
    
    # Create default operator user
    operator_user = User(
        username='operator',
        email='operator@elsewedy.edu.eg',
        full_name='Production Operator',
        role=UserRole.OPERATOR,
        is_active=True
    )
    db.session.add(operator_user)
    
    # Create QC user
    qc_user = User(
        username='qc_inspector',
        email='qc@elsewedy.edu.eg',
        full_name='Quality Control Inspector',
        role=UserRole.QUALITY_CONTROL,
        is_active=True
    )
    db.session.add(qc_user)
    
    print("[INFO] Created 3 default users (admin, operator, qc_inspector)")
    
    # Create sample cable
    sample_cable = Cable(
        serial_number='CABLE-2024-001',
        cable_type='Power Cable',
        diameter_spec=10.0,
        diameter_tolerance=0.1,
        material='Copper',
        insulation_type='PVC',
        manufacturer='EL Sewedy Cables',
        production_date=datetime.now().date(),
        batch_number='BATCH-001',
        quality_status='PENDING',
        notes='Sample cable for testing'
    )
    db.session.add(sample_cable)
    
    print("[INFO] Created 1 sample cable")
    
    # Commit all changes
    db.session.commit()
    print("[INFO] All seed data committed successfully")

def test_connection():
    """Test database connection"""
    print("[INFO] Testing database connection...")
    with app.app_context():
        try:
            # Try to query
            user_count = User.query.count()
            cable_count = Cable.query.count()
            defect_type_count = DefectType.query.count()
            
            print(f"[SUCCESS] Database connection successful!")
            print(f"  - Users: {user_count}")
            print(f"  - Cables: {cable_count}")
            print(f"  - Defect Types: {defect_type_count}")
            return True
        except Exception as e:
            print(f"[ERROR] Database connection failed: {e}")
            return False

if __name__ == '__main__':
    print("="*60)
    print("Cable Defect Detection System - MySQL Database Initialization")
    print("="*60)
    print()
    
    # Initialize database
    init_database()
    
    print()
    print("="*60)
    
    # Test connection
    test_connection()
    
    print()
    print("="*60)
    print("[INFO] Initialization complete. You can now run the Flask app.")
    print("="*60)
