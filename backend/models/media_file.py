from models import db
from datetime import datetime

class MediaFile(db.Model):
    """Stored media files (images/videos)"""
    __tablename__ = 'media_files'
    
    id = db.Column(db.Integer, primary_key=True)
    inspection_id = db.Column(db.Integer, db.ForeignKey('inspections.id'), nullable=True, index=True)
    
    # File information
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_type = db.Column(db.String(50), nullable=False)  # 'image' or 'video'
    file_size = db.Column(db.Integer, nullable=False)  # Size in bytes
    mime_type = db.Column(db.String(100), nullable=True)
    
    # Metadata
    width = db.Column(db.Integer, nullable=True)  # For images/videos
    height = db.Column(db.Integer, nullable=True)  # For images/videos
    duration = db.Column(db.Float, nullable=True)  # For videos (seconds)
    
    # Timestamps
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def to_dict(self):
        """Convert media file to dictionary"""
        return {
            'id': self.id,
            'inspection_id': self.inspection_id,
            'filename': self.filename,
            'file_path': self.file_path,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'mime_type': self.mime_type,
            'width': self.width,
            'height': self.height,
            'duration': self.duration,
            'uploaded_at': self.uploaded_at.isoformat() if self.uploaded_at else None
        }
    
    def __repr__(self):
        return f'<MediaFile {self.id}: {self.filename}>'

