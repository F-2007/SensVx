# MySQL Setup and Testing Guide
## Cable Defect Detection System

## Prerequisites

1. **MySQL Server** (8.0 or higher)
2. **Python 3.8+**
3. **Webcam** (for live camera functionality)
4. **GPU** (optional, for faster detection)

---

## Step 1: Install MySQL

### Windows
1. Download MySQL installer from: https://dev.mysql.com/downloads/installer/
2. Run the installer and select "Developer Default"
3. Set root password during installation (remember this!)
4. Complete the installation

### Verify Installation
Open Command Prompt and run:
```bash
mysql --version
```

---

## Step 2: Create Database

Open MySQL Command Line Client (or MySQL Workbench) and run:

```sql
CREATE DATABASE cable_defect_detection CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Verify:
```sql
SHOW DATABASES;
```

---

## Step 3: Configure Database Connection

1. **Navigate to backend directory**:
   ```bash
   cd "C:\Users\Dell\OneDrive - El Sewedy University of Technology\Desktop\Project 1\backend"
   ```

2. **Edit config.py** (already updated):
   - Default settings use `root` user with empty password
   - If you set a MySQL password, update line 30 in `config.py`:
     ```python
     MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'YOUR_PASSWORD')
     ```

**OR** set environment variable:
```bash
set MYSQL_PASSWORD=your_mysql_password
```

---

## Step 4: Install Python Dependencies

From the backend directory:

```bash
# Install dependencies
pip install -r requirements.txt
```

This will install:
- PyMySQL (MySQL driver)
- Cryptography (required by PyMySQL)
- Flask, SQLAlchemy, and all other dependencies

---

## Step 5: Initialize Database

Run the initialization script:

```bash
python init_db_mysql.py
```

**Expected Output**:
```
============================================================
Cable Defect Detection System - MySQL Database Initialization
============================================================

[INFO] Creating database tables...
[INFO] Dropped all existing tables
[INFO] Created all database tables
[INFO] Seeding initial data...
[INFO] Created 5 defect types
[INFO] Created 3 default users (admin, operator, qc_inspector)
[INFO] Created 1 sample cable
[INFO] All seed data committed successfully
[INFO] Database initialization complete!

============================================================
[INFO] Testing database connection...
[SUCCESS] Database connection successful!
  - Users: 3
  - Cables: 1
  - Defect Types: 5
============================================================
```

If you see errors, check:
- MySQL server is running
- Password is correct in config.py
- Database `cable_defect_detection` exists

---

## Step 6: Start the Flask Application

```bash
python app.py
```

**Expected Output**:
```
[INFO] Pre-loading YOLO model...
[INFO] YOLO model pre-loaded successfully
[INFO] Database tables created/verified
[INFO] Starting Flask server...
[INFO] Database: mysql+pymysql://root@localhost:3306/cable_defect_detection?charset=utf8mb4
[INFO] Model path: ...
[INFO] Server will be available at http://localhost:5000
```

---

## Step 7: Test the System

### 1. **Dashboard** (Main Page)
Open browser: http://localhost:5000

### 2. **Live Camera**
- Navigate to: http://localhost:5000/live_camera
- Click "Start Camera"
- Allow browser to access webcam
- Show cable to camera
- Defects will be detected and highlighted
- Check "Auto-save" to save detections to database

### 3. **Annotation Mode**
- Navigate to: http://localhost:5000/annotation
- Click "Upload Image"
- Draw bounding boxes by clicking and dragging
- Select defect class from dropdown
- Click "Save Annotations"
- Click "Export Dataset" to download training data

### 4. **Upload & Analyze**
- Navigate to: http://localhost:5000/upload
- Upload cable image
- View detection results

### 5. **Analytics**
- Navigate to: http://localhost:5000/analytics
- View defect statistics

---

## Step 8: Verify Database

Use MySQL Workbench or command line to check data:

```sql
USE cable_defect_detection;

-- Check tables
SHOW TABLES;

-- View users
SELECT * FROM users;

-- View defect types
SELECT * FROM defect_types;

-- View cables
SELECT * FROM cables;

-- View recent inspections
SELECT * FROM inspections ORDER BY created_at DESC LIMIT 5;

-- View detections
SELECT d.*, i.inspection_type, dt.name as defect_name
FROM detections d
JOIN inspections i ON d.inspection_id = i.id
LEFT JOIN defect_types dt ON d.defect_type_id = dt.id
ORDER BY d.detected_at DESC LIMIT 10;
```

---

## Default User Accounts

Created during initialization:

1. **Admin**
   - Username: `admin`
   - Role: Admin

2. **Operator**
   - Username: `operator`
   - Role: Operator

3. **QC Inspector**
   - Username: `qc_inspector`
   - Role: Quality Control

---

## API Endpoints

### Live Camera
- `POST /api/camera/start` - Start camera session
- `POST /api/camera/stop` - Stop camera session
- `POST /api/camera/detect` - Process frame
- `GET /api/camera/status` - Get active sessions
- `GET /api/camera/session/<id>/stats` - Session statistics

### Annotation
- `POST /api/annotation/upload_image` - Upload image
- `GET /api/annotation/images/unannotated` - List images
- `POST /api/annotation/save` - Save annotations
- `GET /api/annotation/export` - Export dataset
- `GET /api/annotation/stats` - Annotation statistics

### Detection (Existing)
- `POST /api/upload` - Upload and detect
- `GET /api/inspections` - List inspections
- `GET /api/analytics` - Get analytics

---

## Troubleshooting

### MySQL Connection Error
**Error**: `Can't connect to MySQL server`
- Check MySQL service is running
- Verify credentials in config.py
- Test connection: `mysql -u root -p`

### PyMySQL Not Found
**Error**: `No module named 'pymysql'`
```bash
pip install pymysql cryptography
```

### Model Not Found
**Error**: `Model file not found`
- Check `model/last.pt` exists
- Or place your trained model in the model directory

### Webcam Access Denied
- Allow webcam access in browser settings
- Use HTTPS (or localhost)
- Check webcam is not used by another application

### Database tables not created
```bash
# Re-run initialization
python init_db_mysql.py
```

---

## Next Steps

1. **Train Your Model**: Use annotation mode to create training data
2. **Configure Cameras**: Set up production cameras
3. **Add Users**: Create user accounts for operators
4. **Configure Cables**: Add cable specifications
5. **Production Deployment**: Consider using Gunicorn + Nginx

---

## Production Considerations

### Security
- Change default SECRET_KEY in config.py
- Use environment variables for passwords
- Enable HTTPS

### Performance
- Use connection pooling
- Enable caching (Redis)
- Optimize model (TensorRT)

### Backup
```bash
# Backup database
mysqldump -u root -p cable_defect_detection > backup.sql

# Restore
mysql -u root -p cable_defect_detection < backup.sql
```

---

## Support

For issues or questions:
1. Check troubleshooting section
2. Review logs in terminal
3. Check MySQL error logs
4. Verify Python dependencies

---

**System Ready!** 🚀

Your cable defect detection system is now configured with:
- ✅ MySQL database
- ✅ Live camera detection
- ✅ Annotation mode
- ✅ Real-time detection saving
- ✅ Complete traceability
