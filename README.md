<div align="center">

# SensVX

### AI-Powered Real-Time Industrial Cable Defect Detection Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8-00FFFF?logo=yolo&logoColor=black)](https://docs.ultralytics.com/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

*Automated surface defect inspection, real-time camera monitoring, production analytics, and dataset annotation built with YOLOv8 and Flask.*

</div>

---

## Overview

**SensVX** is a full-stack computer vision quality-control platform designed to automate the inspection of electrical and power cables during manufacturing. Replacing error-prone manual visual inspection, SensVX detects surface defects in real time, tracks cable-level traceability in a relational database, and provides operators and quality-control engineers with live monitoring, analytics, and audit-ready reports.

Developed as an applied industrial vision project at **Elsewedy University of Technology (SUT)** in collaboration with **EL Sewedy Cables R&D**, SensVX combines a trained **YOLOv8** object detection pipeline with a modular **Flask REST API**, an interactive **web dashboard**, and standalone **desktop/webcam utilities**.

### Supported Defect Classes

| Class ID | Defect Type | Description | Default Severity Policy |
| :---: | :--- | :--- | :--- |
| `0` | **Patches** | Surface patches, discoloration, or coating irregularities | Medium (`conf > 0.60`) |
| `1` | **Pitted_surface** | Pitted, corroded, or cratered cable insulation | Critical (`conf > 0.80`) |
| `2` | **Scratch** | Linear abrasions, cuts, or surface scratches | High (`conf > 0.70`) |

---

## Key Features

- **Real-Time Detection Dashboard**: Live camera feed inspection with bounding-box overlays, severity classification, auto-save of defective frames, and instant pass/fail status.
- **Image & Video Upload Analysis**: Upload cable images (`.png`, `.jpg`, `.jpeg`) or videos (`.mp4`, `.avi`, `.mov`) for automated defect detection, result rendering, and database logging.
- **Interactive Annotation Studio**: Draw YOLO-format bounding boxes directly in the browser and export labeled datasets as `.zip` archives (`images/`, `labels/`, `data.yaml`) for active learning.
- **Production Analytics & KPIs**: Track inspection throughput, quality pass rates, defect class distributions, and trend charts backed by SQLAlchemy.
- **Audit & Compliance Reports**: Generate daily, weekly, monthly, or custom-range inspection reports for quality traceability.
- **Zero-Config Database Support**: Runs out of the box with **SQLite**, with first-class support for **MySQL** (or any `DATABASE_URL`) in production.
- **Standalone Training & Desktop Tools**: Hardware-aware YOLOv8 training script (`scripts/train.py`), Tkinter desktop inspection GUI (`scripts/desktop_inference.py`), and lightweight webcam demo (`scripts/webcam_demo.py`).

---

## System Architecture

```mermaid
flowchart LR
    A["Web Dashboard / Live Camera<br/>(HTML, Bootstrap 5, JS)"] -->|REST / FormData| B["Flask API Server<br/>(backend/app.py)"]
    B --> C["YOLOv8 Inference Engine<br/>(model/last.pt)"]
    B --> D["SQLAlchemy ORM<br/>(SQLite / MySQL)"]
    C -->|Detections & Annotated Frames| B
    B -->|Results, Stats & Reports| A
    E["Annotation Studio<br/>(/annotation)"] -->|YOLO Labels + Images| B
    B -->|ZIP Dataset Export| E
```

---

## Model Training & Evaluation

The included model ([`model/last.pt`](model/last.pt)) was trained using **YOLOv8n** for **100 epochs** at `640x640` resolution (`batch=16`, Mosaic `1.0`, Mixup `0.5`, HSV & flip augmentations):

| Metric | Best Checkpoint (Epoch 97) | Final Epoch (Epoch 100) |
| :--- | :---: | :---: |
| **mAP@0.50** | **72.15%** | 71.90% |
| **mAP@0.50:0.95** | **31.20%** | 30.88% |
| **Precision** | **83.94%** | 70.55% |
| **Recall** | 56.44% | **66.54%** |

### Training Curves & Validation Predictions

<p align="center">
  <img src="docs/assets/results.png" alt="YOLOv8 Training Results" width="48%" />
  <img src="docs/assets/BoxPR_curve.png" alt="Precision-Recall Curve" width="48%" />
</p>
<p align="center">
  <img src="docs/assets/confusion_matrix.png" alt="Confusion Matrix" width="48%" />
  <img src="docs/assets/val_batch0_pred.jpg" alt="Validation Batch Predictions" width="48%" />
</p>

---

## Project Structure

```text
sensvx/
├── backend/                     # Flask REST API & YOLOv8 inference service
│   ├── api/                     # Blueprints (detection, camera, analytics, reports, feedback, annotation)
│   ├── models/                  # SQLAlchemy ORM models & YOLOModel singleton
│   ├── database/                # Local SQLite database storage (gitignored)
│   ├── uploads/                 # Uploaded media files (gitignored)
│   ├── results/                 # Annotated output images & videos (gitignored)
│   ├── annotations/             # Saved annotation studio outputs (gitignored)
│   ├── app.py                   # Flask entry point
│   ├── config.py                # SQLite / MySQL & model path configuration
│   ├── init_db.py               # Quick SQLite/default schema initializer
│   ├── init_db_mysql.py         # MySQL schema + seed data initializer
│   └── requirements.txt
│
├── frontend/                    # Web UI served by Flask
│   ├── templates/               # Dashboard, Upload, Live Camera, Analytics, Reports, Annotation
│   └── static/                  # CSS, modular JS, and images
│
├── model/                       # Trained YOLOv8 weights & class configuration
│   ├── last.pt                  # Trained cable defect detection weights (6.25 MB)
│   └── data.yaml                # Class names and dataset split paths
│
├── scripts/                     # Standalone training & desktop utilities
│   ├── train.py                 # Hardware-aware YOLOv8 training script
│   ├── desktop_inference.py     # Tkinter + OpenCV desktop inspection GUI
│   └── webcam_demo.py           # Minimal real-time webcam inference demo
│
├── docs/                        # Project documentation, specs & evaluation plots
│   ├── assets/                  # Training curves and confusion matrix
│   ├── specs/                   # Hardware specs, software docs & project proposal
│   ├── COMPLETE_PROJECT_DOCUMENTATION.md
│   ├── DATABASE_SCHEMA.md
│   ├── MYSQL_SETUP_GUIDE.md
│   └── SETUP_INSTRUCTIONS.md
│
├── .env.example                 # Environment variable template
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/sensvx.git
cd sensvx
```

### 2. Create a Virtual Environment & Install Dependencies

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Run the Web Application

```bash
cd backend
python app.py
```

On startup, SensVX automatically loads [`model/last.pt`](model/last.pt), initializes the SQLite database (`backend/database/sensvx.db`), and starts the server at:

- **Dashboard**: `http://localhost:5000`
- **Upload & Analyze**: `http://localhost:5000/upload`
- **Live Camera**: `http://localhost:5000/live_camera`
- **Analytics**: `http://localhost:5000/analytics`
- **Reports**: `http://localhost:5000/reports`
- **Annotation Studio**: `http://localhost:5000/annotation`

> **Optional — MySQL Database**: By default, SensVX uses SQLite for zero-config startup. To use MySQL in production, copy `.env.example` to `.env`, set `DB_TYPE=mysql` and your `MYSQL_*` credentials (or set `DATABASE_URL`), then run `python backend/init_db_mysql.py`. See [`docs/MYSQL_SETUP_GUIDE.md`](docs/MYSQL_SETUP_GUIDE.md) for full details.

---

## Standalone Scripts

### Train / Fine-Tune YOLOv8

Prepare your dataset following [`model/data.yaml`](model/data.yaml), then run:

```bash
python scripts/train.py --data model/data.yaml --epochs 100
```

The script automatically inspects CPU/RAM/GPU resources, selects optimal batch size and precision, and cleans CUDA memory between epochs.

### Desktop GUI & Webcam Inference

```bash
# Full Tkinter desktop application (image, video scrubbing/recording, webcam)
python scripts/desktop_inference.py

# Lightweight OpenCV webcam feed
python scripts/webcam_demo.py --camera 0 --conf 0.25
```

---

## API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health check |
| `POST` | `/api/upload` | Upload image or video for defect detection |
| `POST` | `/api/detect_frame` | Single-frame detection for dashboard live feed |
| `POST` | `/api/camera/start` | Start a tracked live camera inspection session |
| `POST` | `/api/camera/detect` | Detect defects on a session frame with auto-save |
| `POST` | `/api/camera/stop` | Stop an active camera session and return summary |
| `GET` | `/api/inspections` | Paginated inspection history |
| `GET` | `/api/stats` | Summary KPIs (inspections, defects, quality rate) |
| `GET` | `/api/analytics` | Time-series and defect distribution analytics |
| `GET` | `/api/reports` | List generated inspection reports |
| `POST` | `/api/reports/generate` | Generate a daily, weekly, monthly, or custom report |
| `POST` | `/api/annotation/save` | Save annotated frame and YOLO bounding boxes |
| `GET` | `/api/annotation/export` | Export saved annotations as a YOLO `.zip` archive |
| `POST` | `/api/feedback` | Submit operator feedback |

---

## Multi-Sensor Roadmap & Acknowledgments

SensVX was architected as part of a broader **Multi-Sensor AI Vision System** integrating:
- **2D RGB Vision** (implemented here with YOLOv8 for surface defect detection)
- **3D Depth Sensing** (Intel RealSense / LiDAR for cable diameter, ovality, and necking tolerances per IEC 60811)
- **Thermal / IR Imaging** (subsurface void and insulation fault detection)

See [`docs/COMPLETE_PROJECT_DOCUMENTATION.md`](docs/COMPLETE_PROJECT_DOCUMENTATION.md) for the full system architecture, hardware bill of materials, and standards alignment.

**Institution**: Elsewedy University of Technology (SUT)  
**Industry Partner**: EL Sewedy Cables R&D Department

---

## License

This project is licensed under the [MIT License](LICENSE). Dataset annotations follow their original [Roboflow CC BY 4.0](docs/README.dataset.txt) license.
