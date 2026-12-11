from models import db
from datetime import datetime
from sqlalchemy import Enum
import enum

class DefectSeverityLevel(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class DefectType(db.Model):
    """Defect type reference data for categorizing defects"""
    __tablename__ = 'defect_types'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)  # e.g., "Patches", "Scratch"
    description = db.Column(db.Text, nullable=True)
    
    # Severity and threshold configuration
    default_severity = db.Column(db.Enum(DefectSeverityLevel), nullable=True)
    confidence_threshold = db.Column(db.Float, default=0.5, nullable=False)  # Minimum confidence to report
    acceptable_per_meter = db.Column(db.Integer, nullable=True)  # Max acceptable defects per meter
    
    # Detection configuration
    color_code = db.Column(db.String(7), nullable=True)  # Hex color for UI display (e.g., "#FF0000")
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    detections = db.relationship('Detection', backref='defect_type', lazy=True)
    
    def to_dict(self):
        """Convert defect type to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'default_severity': self.default_severity.value if self.default_severity else None,
            'confidence_threshold': self.confidence_threshold,
            'acceptable_per_meter': self.acceptable_per_meter,
            'color_code': self.color_code,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<DefectType {self.name}>'
