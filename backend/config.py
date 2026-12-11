import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
BASE_DIR = BACKEND_DIR.parent  # Project root

# Model Configuration
MODEL_PATHS = [
    str(BASE_DIR / "model" / "last.pt"),
    str(BASE_DIR / "Project Training" / "last.pt"),
    str(BASE_DIR / "runs" / "detect" / "train" / "weights" / "last.pt"),
]


def get_model_path() -> str:
    """Find and return the best available model path."""
    for path in MODEL_PATHS:
        full_path = Path(path)
        if full_path.exists():
            return str(full_path)
    return "yolov8n.pt"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-in-production"

    # Database Configuration: defaults to SQLite for zero-config local startup.
    # Set DB_TYPE=mysql (or provide DATABASE_URL) to use MySQL/PostgreSQL.
    DB_TYPE = os.environ.get("DB_TYPE", "sqlite").lower()
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
    MYSQL_PORT = os.environ.get("MYSQL_PORT", "3306")
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
    MYSQL_DATABASE = os.environ.get("MYSQL_DATABASE", "cable_defect_detection")

    DATABASE_DIR = BACKEND_DIR / "database"
    DATABASE_DIR.mkdir(exist_ok=True, parents=True)

    if os.environ.get("DATABASE_URL"):
        SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]
    elif DB_TYPE == "mysql":
        SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
            f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4"
        )
    else:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{(DATABASE_DIR / 'sensvx.db').as_posix()}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False

    # File Upload & Storage Configuration
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file size
    UPLOAD_FOLDER = BACKEND_DIR / "uploads"
    RESULTS_FOLDER = BACKEND_DIR / "results"
    ANNOTATIONS_FOLDER = BACKEND_DIR / "annotations"
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "mp4", "avi", "mov"}

    UPLOAD_FOLDER.mkdir(exist_ok=True, parents=True)
    RESULTS_FOLDER.mkdir(exist_ok=True, parents=True)
    (RESULTS_FOLDER / "images").mkdir(exist_ok=True, parents=True)
    (RESULTS_FOLDER / "videos").mkdir(exist_ok=True, parents=True)
    (ANNOTATIONS_FOLDER / "images").mkdir(exist_ok=True, parents=True)
    (ANNOTATIONS_FOLDER / "labels").mkdir(exist_ok=True, parents=True)

    MODEL_PATH = get_model_path()
