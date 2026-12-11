from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import all models here so they're registered with SQLAlchemy
from models.user import User
from models.cable import Cable
from models.defect_type import DefectType
from models.inspection import Inspection
from models.detection import Detection
from models.media_file import MediaFile
from models.report import Report
from models.feedback import Feedback

__all__ = ['db', 'User', 'Cable', 'DefectType', 'Inspection', 'Detection', 'MediaFile', 'Report', 'Feedback']

