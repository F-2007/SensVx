# Database Schema Documentation

## Overview

The Cable Defect Detection System uses SQLite for development and supports PostgreSQL for production. The database schema is designed to track inspections, detections, media files, reports, and user feedback.

## Database Choice Recommendations

### Development: SQLite
- **Pros**: No setup required, file-based, perfect for development
- **Cons**: Limited concurrency, not suitable for production
- **Use when**: Developing locally, testing, small deployments

### Production: PostgreSQL (Recommended)
- **Pros**: Robust, scalable, excellent performance, ACID compliant
- **Cons**: Requires setup and configuration
- **Use when**: Production deployment, multiple users, high volume

## Database Tables

### 1. `inspections`
Main table storing each inspection session.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| cable_id | VARCHAR(100) | Optional cable identifier |
| inspection_type | VARCHAR(50) | 'image', 'video', or 'camera' |
| status | ENUM | pending, processing, completed, failed |
| original_filename | VARCHAR(255) | Original uploaded filename |
| file_path | VARCHAR(500) | Path to uploaded file |
| file_size | INTEGER | File size in bytes |
| file_type | VARCHAR(50) | MIME type |
| result_image_path | VARCHAR(500) | Path to annotated result image |
| result_video_path | VARCHAR(500) | Path to processed result video |
| total_defects | INTEGER | Number of defects detected |
| processing_time | FLOAT | Processing time in seconds |
| created_at | DATETIME | Inspection creation timestamp |
| completed_at | DATETIME | Inspection completion timestamp |

**Indexes:**
- `id` (primary key)
- `cable_id`
- `created_at`
- `status`

### 2. `detections`
Stores individual defect detections within an inspection.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| inspection_id | INTEGER | Foreign key to inspections |
| defect_class | VARCHAR(100) | Defect type (Patches, Pitted_surface, Scratch) |
| confidence | FLOAT | Confidence score (0-1) |
| bbox_x1 | FLOAT | Bounding box x1 (normalized) |
| bbox_y1 | FLOAT | Bounding box y1 (normalized) |
| bbox_x2 | FLOAT | Bounding box x2 (normalized) |
| bbox_y2 | FLOAT | Bounding box y2 (normalized) |
| severity | ENUM | low, medium, high, critical |
| location_cm | FLOAT | Location on cable in cm (optional) |
| notes | TEXT | Additional notes |
| detected_at | DATETIME | Detection timestamp |

**Indexes:**
- `id` (primary key)
- `inspection_id` (foreign key)
- `defect_class`
- `severity`

**Relationships:**
- Many-to-one with `inspections`

### 3. `media_files`
Tracks stored media files.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| inspection_id | INTEGER | Foreign key to inspections (nullable) |
| filename | VARCHAR(255) | Filename |
| file_path | VARCHAR(500) | Full file path |
| file_type | VARCHAR(50) | 'image' or 'video' |
| file_size | INTEGER | File size in bytes |
| mime_type | VARCHAR(100) | MIME type |
| width | INTEGER | Image/video width |
| height | INTEGER | Image/video height |
| duration | FLOAT | Video duration in seconds |
| uploaded_at | DATETIME | Upload timestamp |

**Indexes:**
- `id` (primary key)
- `inspection_id` (foreign key)
- `uploaded_at`

### 4. `reports`
Stores generated reports.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| report_id | VARCHAR(50) | Unique report identifier (e.g., RPT-2024-001) |
| report_type | ENUM | daily, weekly, monthly, custom |
| status | ENUM | generating, completed, failed |
| start_date | DATETIME | Report start date |
| end_date | DATETIME | Report end date |
| summary_data | TEXT | JSON string with summary statistics |
| file_path | VARCHAR(500) | Path to generated report file |
| total_inspections | INTEGER | Total inspections in period |
| total_defects | INTEGER | Total defects in period |
| defects_by_type | TEXT | JSON string with defects by type |
| created_at | DATETIME | Report creation timestamp |
| generated_at | DATETIME | Report generation completion timestamp |

**Indexes:**
- `id` (primary key)
- `report_id` (unique)
- `created_at`

### 5. `feedback`
Stores user feedback on detections.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| inspection_id | INTEGER | Foreign key to inspections (nullable) |
| user_name | VARCHAR(100) | User name |
| rating | INTEGER | Rating 1-5 stars |
| comments | TEXT | Feedback comments |
| created_at | DATETIME | Feedback timestamp |

**Indexes:**
- `id` (primary key)
- `inspection_id` (foreign key)
- `created_at`

## Entity Relationships

```
inspections (1) ──< (many) detections
inspections (1) ──< (many) media_files
inspections (1) ──< (many) feedback
```

## Database Initialization

The database is automatically created when you run the Flask application for the first time. Tables are created using SQLAlchemy's `db.create_all()`.

To manually initialize:
```bash
python init_db.py
```

## Migration Strategy

For production, use Flask-Migrate:

```bash
# Initialize migrations
flask db init

# Create migration
flask db migrate -m "Description"

# Apply migration
flask db upgrade
```

## Performance Considerations

1. **Indexes**: All foreign keys and frequently queried columns are indexed
2. **Pagination**: API endpoints support pagination for large datasets
3. **Caching**: Consider Redis for frequently accessed analytics data
4. **Archiving**: Implement data archiving for old inspections

## Backup Recommendations

1. **SQLite**: Simply copy the `.db` file
2. **PostgreSQL**: Use `pg_dump` for regular backups
3. **Automated Backups**: Set up daily automated backups
4. **File Storage**: Backup `uploads/` and `results/` directories

## Production Setup

1. **Use PostgreSQL**:
   ```python
   SQLALCHEMY_DATABASE_URI = 'postgresql://user:password@localhost/cable_defects'
   ```

2. **Connection Pooling**: Configure SQLAlchemy connection pool
3. **Environment Variables**: Store database credentials securely
4. **Monitoring**: Set up database monitoring and alerts

