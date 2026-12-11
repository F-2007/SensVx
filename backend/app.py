from flask import Flask, render_template, send_from_directory
from flask_cors import CORS
from config import Config
from models import db
from api.detection import detection_bp
from api.analytics import analytics_bp
from api.reports import reports_bp
from api.feedback import feedback_bp
from api.camera import camera_bp
from api.annotation import annotation_bp
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
FRONTEND_DIR = PROJECT_ROOT / 'frontend'

app = Flask(__name__, 
            template_folder=str(FRONTEND_DIR / 'templates'),
            static_folder=str(FRONTEND_DIR / 'static'))
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Enable CORS
CORS(app)

# Pre-load YOLO model at startup to avoid delay on first request
print("[INFO] Pre-loading YOLO model...")
try:
    from models.yolo_model import YOLOModel
    _ = YOLOModel()  # Initialize model singleton
    print("[INFO] YOLO model pre-loaded successfully")
except Exception as e:
    print(f"[WARNING] Failed to pre-load YOLO model: {e}")
    print("[INFO] Model will be loaded on first use")

# Register blueprints
app.register_blueprint(detection_bp, url_prefix='/api')
app.register_blueprint(analytics_bp, url_prefix='/api')
app.register_blueprint(reports_bp, url_prefix='/api')
app.register_blueprint(feedback_bp, url_prefix='/api')
app.register_blueprint(camera_bp, url_prefix='/api')
app.register_blueprint(annotation_bp, url_prefix='/api')

# Create database tables
with app.app_context():
    db.create_all()
    print("[INFO] Database tables created/verified")

# Serve static files from ui folder
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload')
def upload():
    return render_template('upload.html')

@app.route('/analytics')
def analytics():
    return render_template('analytics.html')

@app.route('/reports')
def reports():
    return render_template('reports.html')

@app.route('/live_camera')
def live_camera():
    return render_template('live_camera.html')

@app.route('/annotation')
def annotation():
    return render_template('annotation.html')

# Serve static assets
@app.route('/assets/<path:filename>')
def assets(filename):
    return send_from_directory(str(FRONTEND_DIR / 'static'), filename)

@app.route('/public/<path:filename>')
def public(filename):
    return send_from_directory(str(FRONTEND_DIR / 'static' / 'images'), filename)

@app.route('/images/<path:filename>')
def images(filename):
    return send_from_directory(str(FRONTEND_DIR / 'static' / 'images'), filename)

# Health check endpoint
@app.route('/api/health')
def health():
    return {'status': 'ok', 'service': 'SensVX', 'message': 'SensVX Cable Defect Detection API is running'}

if __name__ == '__main__':
    print(f"[INFO] Starting Flask server...")
    print(f"[INFO] Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"[INFO] Model path: {Config.MODEL_PATH}")
    print(f"[INFO] Server will be available at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)

