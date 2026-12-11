from models import db
from datetime import datetime
from sqlalchemy import Enum
import enum

class DefectSeverity(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Detection(db.Model):
    """Individual defect detection within an inspection"""
    __tablename__ = 'detections'
    
    id = db.Column(db.Integer, primary_key=True)
    inspection_id = db.Column(db.Integer, db.ForeignKey('inspections.id'), nullable=False, index=True)
    defect_type_id = db.Column(db.Integer, db.ForeignKey('defect_types.id'), nullable=True, index=True)
    
    # Detection details
    defect_class = db.Column(db.String(100), nullable=False, index=True)  # 'Patches', 'Pitted_surface', 'Scratch'
    frame_number = db.Column(db.Integer, nullable=True)  # For video/camera detections
    confidence = db.Column(db.Float, nullable=False)  # Confidence score 0-1
    
    # Bounding box coordinates (normalized 0-1)
    bbox_x1 = db.Column(db.Float, nullable=False)
    bbox_y1 = db.Column(db.Float, nullable=False)
    bbox_x2 = db.Column(db.Float, nullable=False)
    bbox_y2 = db.Column(db.Float, nullable=False)
    
    # Additional metadata
    severity = db.Column(db.Enum(DefectSeverity), nullable=True)
    distance_meters = db.Column(db.Float, nullable=True)  # Distance along cable in meters
    notes = db.Column(db.Text, nullable=True)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)  # QC verification flag
    
    # Timestamp
    detected_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        """Convert detection to dictionary"""
        return {
            'id': self.id,
            'inspection_id': self.inspection_id,
            'defect_type_id': self.defect_type_id,
            'defect_class': self.defect_class,
            'confidence': round(self.confidence * 100, 2),  # Convert to percentage
            'bbox': [self.bbox_x1, self.bbox_y1, self.bbox_x2, self.bbox_y2],
            'severity': self.severity.value if self.severity else None,
            'frame_number': self.frame_number,
            'distance_meters': self.distance_meters,
            'notes': self.notes,
            'is_verified': self.is_verified,
            'detected_at': self.detected_at.isoformat() if self.detected_at else None
        }
    
    def __repr__(self):
        return f'<Detection {self.id}: {self.defect_class} ({self.confidence:.2%})>'

