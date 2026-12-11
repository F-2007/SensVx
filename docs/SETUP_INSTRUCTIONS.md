# Setup Instructions - Cable Defect Detection System

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Flask Structure
```bash
python setup.py
```
This will copy UI files to the correct Flask directories.

### 3. Initialize Database
```bash
python init_db.py
```
This creates the SQLite database and all tables.

### 4. Run the Application
```bash
python app.py
```

The application will be available at: **http://localhost:5000**

## Project Structure

```
Project 1/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── init_db.py            # Database initialization
├── setup.py              # UI file setup script
│
├── api/                  # API endpoints
│   ├── detection.py      # Detection endpoints
│   ├── analytics.py     # Analytics endpoints
│   ├── reports.py       # Reports endpoints
│   └── feedback.py      # Feedback endpoints
│
├── models/               # Database models
│   ├── inspection.py     # Inspection model
│   ├── detection.py     # Detection model
│   ├── media_file.py    # Media file model
│   ├── report.py        # Report model
│   ├── feedback.py      # Feedback model
│   └── yolo_model.py    # YOLO model wrapper
│
├── templates/            # HTML templates (copied from ui/)
│   ├── index.html
│   ├── upload.html
│   ├── analytics.html
│   └── reports.html
│
├── static/               # Static files (copied from ui/)
│   ├── assets/
│   │   ├── css/
│   │   └── js/
│   └── public/
│
├── uploads/              # Uploaded files storage
├── results/              # Detection results storage
│   ├── images/
│   └── videos/
│
└── cable_defect_detection.db  # SQLite database (created on first run)
```

## Database Configuration

### Development (SQLite - Default)
No configuration needed. Database is created automatically at:
- `cable_defect_detection.db`

### Production (PostgreSQL)
1. Install PostgreSQL
2. Create database:
   ```sql
   CREATE DATABASE cable_defects;
   ```
3. Set environment variable:
   ```bash
   export DATABASE_URL=postgresql://user:password@localhost/cable_defects
   ```
4. Update `config.py` if needed

## Model Path

The system automatically looks for the model in this order:
1. `Project Training/last.pt`
2. `runs/detect/train/weights/last.pt`
3. `last.pt`
4. Falls back to `yolov8n.pt`

## API Endpoints

### Detection
- `POST /api/upload` - Upload and analyze image/video
- `POST /api/detect_frame` - Detect on single frame
- `GET /api/inspections` - Get list of inspections
- `GET /api/inspections/<id>` - Get specific inspection
- `GET /api/results/<filename>` - Get result file

### Analytics
- `GET /api/stats` - Get dashboard statistics
- `GET /api/analytics` - Get analytics data for charts
- `GET /api/performance` - Get performance metrics

### Reports
- `GET /api/reports` - Get list of reports
- `GET /api/reports/<report_id>` - Get specific report
- `POST /api/reports/generate` - Generate new report

### Feedback
- `POST /api/feedback` - Submit feedback
- `GET /api/feedback` - Get recent feedback

## Features

✅ **Image/Video Upload & Analysis**
- Upload images or videos for defect detection
- Real-time YOLO model inference
- Annotated results with bounding boxes

✅ **Database Storage**
- All inspections stored in SQL database
- Individual detections tracked
- Historical data for analytics

✅ **Dashboard**
- Real-time statistics
- Recent activity feed
- System status monitoring

✅ **Analytics**
- Defect trends over time
- Distribution by type and severity
- Performance metrics

✅ **Reports**
- Generate daily/weekly/monthly reports
- Custom date range reports
- Export and print functionality

✅ **Feedback System**
- User ratings and comments
- Linked to inspections

## Troubleshooting

### Model Not Found
- Ensure `last.pt` exists in one of the expected locations
- Check `config.py` for model path configuration

### Database Errors
- Delete `cable_defect_detection.db` and run `python init_db.py` again
- Check file permissions

### Port Already in Use
- Change port in `app.py`: `app.run(port=5001)`
- Or kill the process using port 5000

### Static Files Not Loading
- Run `python setup.py` again
- Check that `static/` directory exists

## Production Deployment

1. **Use PostgreSQL** instead of SQLite
2. **Set environment variables**:
   - `DATABASE_URL`
   - `SECRET_KEY`
3. **Use a production WSGI server**:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```
4. **Configure reverse proxy** (nginx/Apache)
5. **Enable HTTPS**
6. **Set up database backups**
7. **Configure logging**

## Next Steps

1. Test the upload functionality
2. Check database entries
3. Generate test reports
4. Review analytics data
5. Customize UI if needed

For more details, see:
- `README_BACKEND.md` - Backend documentation
- `DATABASE_SCHEMA.md` - Database schema details

