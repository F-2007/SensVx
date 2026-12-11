from models import db
from datetime import datetime

class Cable(db.Model):
    """Cable model for tracking cable specifications and production"""
    __tablename__ = 'cables'
    
    id = db.Column(db.Integer, primary_key=True)
    serial_number = db.Column(db.String(100), unique=True, nullable=False, index=True)
    cable_type = db.Column(db.String(100), nullable=False)  # e.g., "Power Cable", "Data Cable"
    
    # Specifications
    diameter_spec = db.Column(db.Float, nullable=True)  # Specified diameter in mm
    diameter_tolerance = db.Column(db.Float, nullable=True)  # Tolerance in mm (e.g., ±0.1)
    material = db.Column(db.String(100), nullable=True)  # e.g., "Copper", "Aluminum"
    insulation_type = db.Column(db.String(100), nullable=True)  # e.g., "PVC", "XLPE"
    
    # Production information
    manufacturer = db.Column(db.String(255), nullable=True)
    production_date = db.Column(db.Date, nullable=True)
    batch_number = db.Column(db.String(100), nullable=True, index=True)
    
    # Quality status
    quality_status = db.Column(db.String(50), nullable=True)  # "PASS", "FAIL", "PENDING"
    notes = db.Column(db.Text, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    inspections = db.relationship('Inspection', backref='cable', lazy=True)
    
    def to_dict(self):
        """Convert cable to dictionary"""
        return {
            'id': self.id,
            'serial_number': self.serial_number,
            'cable_type': self.cable_type,
            'diameter_spec': self.diameter_spec,
            'diameter_tolerance': self.diameter_tolerance,
            'material': self.material,
            'insulation_type': self.insulation_type,
            'manufacturer': self.manufacturer,
            'production_date': self.production_date.isoformat() if self.production_date else None,
            'batch_number': self.batch_number,
            'quality_status': self.quality_status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Cable {self.serial_number}: {self.cable_type}>'
