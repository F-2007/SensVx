from models import db
from datetime import datetime
from sqlalchemy import Enum
import enum

class ReportType(enum.Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    CUSTOM = "custom"

class ReportStatus(enum.Enum):
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"

class Report(db.Model):
    """Generated reports"""
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.String(50), unique=True, nullable=False, index=True)  # e.g., 'RPT-2024-001'
    report_type = db.Column(db.Enum(ReportType), nullable=False)
    status = db.Column(db.Enum(ReportStatus), default=ReportStatus.GENERATING, nullable=False)
    
    # Date range
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    
    # Report data (stored as JSON)
    summary_data = db.Column(db.Text, nullable=True)  # JSON string with summary stats
    file_path = db.Column(db.String(500), nullable=True)  # Path to generated PDF/HTML report
    
    # Statistics (cached for quick access)
    total_inspections = db.Column(db.Integer, default=0)
    total_defects = db.Column(db.Integer, default=0)
    defects_by_type = db.Column(db.Text, nullable=True)  # JSON string
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    generated_at = db.Column(db.DateTime, nullable=True)
    
    def to_dict(self):
        """Convert report to dictionary"""
        import json
        return {
            'id': self.id,
            'report_id': self.report_id,
            'report_type': self.report_type.value if self.report_type else None,
            'status': self.status.value if self.status else None,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'total_inspections': self.total_inspections,
            'total_defects': self.total_defects,
            'defects_by_type': json.loads(self.defects_by_type) if self.defects_by_type else {},
            'file_path': self.file_path,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'generated_at': self.generated_at.isoformat() if self.generated_at else None
        }
    
    def __repr__(self):
        return f'<Report {self.report_id}: {self.report_type.value}>'

