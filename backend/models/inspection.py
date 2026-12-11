from models import db
from datetime import datetime
from sqlalchemy import Enum
import enum

class InspectionStatus(enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Inspection(db.Model):
    """Main inspection record - represents a single inspection session"""
    __tablename__ = 'inspections'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True, index=True)  # Inspector/operator
    cable_id = db.Column(db.Integer, db.ForeignKey('cables.id'), nullable=True, index=True)  # Cable reference
    
    # Session grouping (for live camera inspections)
    session_id = db.Column(db.String(100), nullable=True, index=True)  # Groups related inspections
    
    inspection_type = db.Column(db.String(50), nullable=False)  # 'image', 'video', 'camera'
    status = db.Column(db.Enum(InspectionStatus), default=InspectionStatus.PENDING, nullable=False)
    
    # File information
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=True)
    file_size = db.Column(db.Integer, nullable=True)  # Size in bytes
    file_type = db.Column(db.String(50), nullable=True)  # MIME type
    
    # Results
    result_image_path = db.Column(db.String(500), nullable=True)
    result_video_path = db.Column(db.String(500), nullable=True)
    total_defects = db.Column(db.Integer, default=0)
    processing_time = db.Column(db.Float, nullable=True)  # Processing time in seconds
    
    # Quality assessment
    quality_status = db.Column(db.String(20), nullable=True)  # 'PASS', 'FAIL', 'REVIEW'
    notes = db.Column(db.Text, nullable=True)  # Operator notes
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    detections = db.relationship('Detection', backref='inspection', lazy=True, cascade='all, delete-orphan')
    media_files = db.relationship('MediaFile', backref='inspection', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert inspection to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'cable_id': self.cable_id,
            'session_id': self.session_id,
            'inspection_type': self.inspection_type,
            'status': self.status.value if self.status else None,
            'original_filename': self.original_filename,
            'file_size': self.file_size,
            'file_type': self.file_type,
            'total_defects': self.total_defects,
            'processing_time': self.processing_time,
            'quality_status': self.quality_status,
            'notes': self.notes,
            'result_image_path': self.result_image_path,
            'result_video_path': self.result_video_path,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'detections': [d.to_dict() for d in self.detections]
        }
    
    def __repr__(self):
        return f'<Inspection {self.id}: {self.original_filename}>'

