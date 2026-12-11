# Multi-Sensor AI Vision System for Cable Defect Detection
## Complete Project Documentation

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Hardware Components](#hardware-components)
4. [Software System](#software-system)
5. [AI Detection Pipeline](#ai-detection-pipeline)
6. [Database Design](#database-design)
7. [Training Scripts](#training-scripts)
8. [User Interface](#user-interface)
9. [Industry Collaboration](#industry-collaboration)
10. [Performance Metrics](#performance-metrics)
11. [Implementation Roadmap](#implementation-roadmap)
12. [References](#references)

---

## 🎯 Project Overview

### Project Title
**Multi-Sensor AI Vision System for Cable Defect Detection**

### Description
This project is an automated, real-time cable defect detection platform that integrates:
- **2D Computer Vision** (RGB Camera)
- **3D Depth Sensing** (Intel RealSense/LiDAR)
- **Thermal/IR Imaging** (Infrared sensors)
- **Deep Learning** (YOLOv8/YOLOv10)

The system detects surface defects, dimensional anomalies, and subsurface faults in cable manufacturing with high accuracy and speed.

### Key Features
- Multi-sensor hardware enclosure
- AI detection pipeline (real-time)
- Web-based dashboard
- SQL database for traceability and analytics
- Integration with industrial partners (EL Sewedy Cables R&D)

### Institution
**Elsewedy University of Technology (SUT)**

### Industry Partner
**EL Sewedy Cables R&D Department**

---

## 🏗️ System Architecture

### 5.1 Hardware Architecture

#### Sensors
1. **Intel RealSense RGB-D Camera**
   - RGB imaging
   - Depth sensing
   - Infrared capability

2. **Thermal/IR Sensor** (Optional)
   - Subsurface defect detection
   - Heat pattern analysis

3. **Controlled LED Illumination**
   - Polarized lighting
   - Diffused illumination

#### Computing Infrastructure
- **NVIDIA Jetson / GPU workstation**
  - Real-time AI processing
  - TensorRT optimization
  - Processing speed: >20 fps

- **FPGA-based trigger synchronization**
  - Multi-sensor coordination
  - Precise timing control

- **High-speed SSD logging**
  - Fast data storage
  - Image archival

#### Mechanical Housing
- **Manufacturing Status**: 70% complete
- **Features**:
  - Vibration-isolated sensor mounts
  - Cooling system
  - Cable guidance system
  - Modular sensor rails for alignment

### 5.2 Software Architecture

#### Frontend (Dashboard)
- Real-time inspection visualization
- Defect highlighting
- Analytics for production trends
- System health monitoring

#### Backend
- Python CV/AI processing pipeline
- REST API for dashboard-machine communication

#### Database (MySQL)
Stores:
- Inspection sessions
- Defect classifications
- Cable serialization
- Images and sensor data
- Logs and audit trails

---

## 🔧 Hardware Components

### 1. Computer Vision (2D Camera)

**Purpose**: Detect surface defects on cables

**Technology**:
- Industrial 2D camera
- Convolutional Neural Networks (CNN)
- YOLOv8/YOLOv10 models

**Capabilities**:
- Real-time defect detection
- High speed and accuracy
- Detects: scratches, cracks, surface anomalies

**Technical Considerations**:
- Requires stable lighting and precise calibration
- Uses Focal Loss for small defect detection
- Data augmentation for training diversity

### 2. 3D Depth Sensor (LiDAR/Intel RealSense)

**Purpose**: Measure geometric dimensions

**Measurements**:
- Cable diameter
- Ovality (elliptical deformation)
- Necking detection
- Concentricity

**Technology**:
- Point Cloud generation
- RANSAC algorithm for circle/cylinder fitting
- Extracts real diameter and detects deformations

**Standards Compliance**:
- IEC 60811 specifications
- Ensures mechanical specification conformity

### 3. Thermal/Infrared Imaging

**Purpose**: Detect internal defects

**Defects Detected**:
- Air bubbles
- Internal voids
- Insulation problems
- Subsurface anomalies

**Methods**:
- Passive thermography
- Active thermography (external heat source)
- Heat pattern analysis

**Technology**:
- IR camera
- Thermal signature analysis
- Phase analysis for internal fault detection

### 4. Multi-Sensor Fusion

**Integration Strategies**:

1. **Early Fusion (Feature-level)**
   - Combines features from all sensors in CNN layers
   - Deep integration

2. **Middle Fusion (Embedding-level)**
   - Converts sensor data to embeddings
   - Merges representations

3. **Late Fusion (Decision-level)** ✅ *Preferred for industrial applications*
   - Independent sensor decisions
   - Combined final decision (voting/averaging)
   - More flexible and less complex

---

## 💻 Software System

### Dashboard Pages

#### 1. Dashboard (Main)
**Role**: Critical for real-time monitoring

**Features**:
- Live camera feed
- Real-time defect highlighting
- Pass/Fail decision display
- Operator awareness enhancement
- Decision-making support

**Importance**:
- Simplifies complex inspection data
- User-friendly interface
- Ensures production consistency
- Provides essential visual insights

#### 2. Analytics Page
**Role**: Data-driven quality control

**Features**:
- Defect frequency graphs
- Category breakdown
- Long-term production trends
- KPI visualization
- Pattern identification

**Importance**:
- Supports strategic decision-making
- Identifies emerging issues
- Optimizes production workflows
- Enables continuous improvement

#### 3. Inspection Reports Page
**Role**: Complete traceability

**Features**:
- Structured database-backed table
- Filter and search capabilities
- Export functionality (PDF/CSV)
- Historical review
- Audit support

**Importance**:
- Maintains verifiable records
- Supports compliance
- Long-term quality analysis

#### 4. Upload and Analysis
**Role**: Offline testing and validation

**Features**:
- Drag-and-drop media import
- External defect review
- AI model validation
- Re-inspection capability

**Importance**:
- Flexibility beyond real-time detection
- Model testing
- Quality assurance validation

#### 5. Feedback Page
**Role**: User engagement and system improvement

**Features**:
- System preference controls
- User feedback submission
- Developer communication
- Continuous refinement suggestions

**Importance**:
- Enhances personalization
- Improves user experience
- Supports system evolution

### Live Demonstrations

**UI Demo**: [GitHub Pages](https://nadakarram.github.io/cableDefectDashbourd/)

**Video Demo**: [Google Drive](https://drive.google.com/file/d/13H49xyRw2o_ikfUxBo5amAr_Zj6b8U9S/view?usp=drive_link)

---

## 🤖 AI Detection Pipeline

### 6.1 Dataset Development & Strategy

#### Initial Dataset
- **Public datasets**: MVTec AD, NEU Surface Defects
- **Limitations**: 
  - Controlled lighting
  - Limited variation
  - Missing real Egyptian factory conditions

#### Enhanced Dataset (EL Sewedy Partnership)
- **Target**: 500+ real cable samples
- **Captured in**: Factory environment
- **Includes**:
  - Scratches, abrasions
  - Necking, bulges
  - Over/under-diameter cases
  - Discoloration
  - Rare defects

#### Annotation
- **Tools**: CVAT / Label Studio
- **Format**: Multi-class bounding boxes + severity tags

#### Augmentation Techniques
- Rotation
- Brightness & contrast shift
- Synthetic defect overlay
- Gaussian noise

### 7.1 YOLO-Based Model Training

```python
Training Configuration:
- Epochs: 150
- Batch size: 16
- Image size: 640
- Learning rate: 1e-4 (conservative for fine-tuning)
- Patience: 20 (early stopping)
- Transfer learning: Using pre-trained YOLO
- Multi-modal input: RGB + depth
```

### 7.2 Defect Types Detected

1. **Surface Defects**:
   - Scratches
   - Dents
   - Surface abrasions
   - Discoloration

2. **Dimensional Defects**:
   - Necking
   - Bulges
   - Diameter variations
   - Material deformities

3. **Subsurface Defects**:
   - Internal voids
   - Air bubbles
   - Thermal anomalies

### 7.3 Multi-Sensor Fusion Approaches

#### Early Fusion
- Depth + RGB passed into CNN layers
- Deep feature integration

#### Late Fusion
- Independent detectors
- Combined decision layer
- More robust for industrial use

#### Cross-Sensor Consistency
- 2D ROI projected to 3D point cloud
- Precision measurement validation

### 8. Defect Detection Methodology

#### 8.1 2D Vision (RGB)
**Used for**:
- Texture abnormalities
- Scratch detection
- Color anomalies

#### 8.2 3D Vision (Depth/LiDAR)
**Used for**:
- Diameter measurement
- Ovality
- Necking
- Surface deformation height

#### 8.3 Thermal/IR
**Used for**:
- Subsurface heating
- Internal structural faults

---

## 🗄️ Database Design

### Why MySQL?

**Selected for**:
- Stability and scalability
- ACID compliance
- High-frequency industrial data handling
- Structured relations support
- Clean, organized, query-optimized storage

### Key Tables

1. **Users**
   - Role management
   - Permissions

2. **Cables**
   - Serial number
   - Type
   - Material specifications

3. **Inspections**
   - Timestamps
   - Operator information
   - Status (Pass/Fail)

4. **Defects**
   - Defect type
   - Severity level
   - Coordinates/location
   - Distance along cable

5. **Images**
   - RGB image paths
   - Depth data paths
   - IR image paths

### Sample Database Records

#### Inspection Table
- Inspector name
- Cable serial number
- Timestamps
- Inspection status (routine, pre-shipment, defect-flagged)

#### Defect Table
- Defect IDs
- Descriptions
- Distance along cable
- Severity levels
- Defect type IDs

#### Defect Analytics Query
- Defect density per meter
- Severity aggregation
- Critical defect counts at each meter mark
- Average defect size (width × height)
- High-risk zone identification

### Database Features

- Full traceability across production lifecycle
- Reliable storage with fast retrieval
- Analytics integration
- AI detection pipeline integration
- Export capabilities (PDF/CSV)

---

## 🎓 Training Scripts

### 7.1 Advanced Training Script (`Train DX.py`)

**Features**:
- **Automatic/Manual Settings**: User choice for configuration
- **System Info Check**: CPU, RAM, GPU detection
- **Feasibility Check**: Validates training capability
- **Memory Management**: RAM and GPU cache clearing
- **Label Fixing**: Validates and corrects annotation files
- **Resume Training**: Checkpoint detection and resumption

#### Key Functions

##### 1. Memory Management
```python
def clear_memory():
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
```

##### 2. Label Validation
```python
def fix_labels(label_dir, image_dir):
    # Fixes empty labels
    # Validates bounding box coordinates (0-1 range)
    # Corrects out-of-range values
```

##### 3. Auto Settings
```python
def auto_settings():
    # Detects GPU/CPU
    # Determines optimal batch size
    # Sets image size based on memory
    # Configures workers and precision
```

**GPU Memory Settings**:
- < 2GB VRAM: batch=2, imgsz=416, half=False
- < 4GB VRAM: batch=4, imgsz=512, half=True
- ≥ 4GB VRAM: batch=8, imgsz=640, half=True

**CPU Settings**:
- < 16GB RAM: batch=2, imgsz=416
- ≥ 16GB RAM: batch=4, imgsz=512

##### 4. System Info Check
```python
def check_system_info():
    # CPU name, cores, threads
    # RAM capacity
    # GPU name, VRAM, compute capability
```

##### 5. Feasibility Check
```python
def check_feasibility(device, imgsz, batch):
    # Warns if VRAM < 2GB
    # Validates settings for low VRAM
    # Checks RAM for CPU training
```

#### Training Configuration

```python
model.train(
    data="data.yaml",
    epochs=100,
    resume=resume_flag,
    imgsz=imgsz,
    batch=batch,
    workers=workers,
    device=device,
    half=use_half,
    augment=True,
    mosaic=1.0,
    mixup=0.5,
    hsv_h=0.015,
    hsv_s=0.7,
    hsv_v=0.4,
    fliplr=0.5,
    flipud=0.0,
    translate=0.1,
    save=True,
    save_period=1
)
```

**Augmentation Parameters**:
- Mosaic augmentation: 100%
- Mixup augmentation: 50%
- HSV color space adjustment
- Horizontal flip: 50%
- Translation: 10%

### 7.2 Simple Training Script (`train.py`)

**Basic Configuration**:
```python
model = YOLO("last.pt")  # Resume from checkpoint

model.train(
    data="conf.yaml",
    epochs=150,
    batch=16,
    imgsz=640,
    lr0=1e-4,  # Lower learning rate for fine-tuning
    patience=20,  # Early stopping
    verbose=True
)
```

**Features**:
- Simplified configuration
- Fine-tuning focus
- Early stopping support
- Checkpoint resumption

---

## 📊 Industry Collaboration

### Problem Statement

**Current Issues in Cable Manufacturing**:
- 15–20% human error rate due to fatigue
- Low throughput (cannot match >10 Hz extrusion speeds)
- No dimensional or thermal insight
- No automated traceability or analytics

**Industry Need**:
- Egyptian energy and cable industry expansion
- More reliable quality control required
- Reduction of manual inspection dependency

### EL Sewedy Cables R&D Collaboration

**Contributions**:
1. Real defect cable samples
2. Factory lighting and environmental conditions
3. Technical QC expertise
4. Potential pilot testing facility

**Benefits**:
- Industry-validated system
- Realistic deployment scenarios
- Real-world data collection

### Project Objectives

1. Develop CNN/YOLO-based 2D model for surface defects
2. Integrate Intel RealSense for dimensional measurements
3. Integrate thermal/IR for subsurface detection
4. Build unified hardware prototype
5. Develop inspection dashboard + MySQL database
6. Achieve < 2 seconds cycle time
7. Validate using EL Sewedy datasets

---

## 📈 Performance Metrics

### 12.1 QC Metrics

**Model Performance**:
- Confusion matrix
- Precision/Recall
- mAP@0.50–0.95
- GR&R (Gauge Repeatability and Reproducibility)
- Cpk for diameter stability

### Performance Targets

- **Detection Accuracy**: >95%
- **False Positive Rate**: <5%
- **Processing Time**: <2 seconds per inspection
- **Cable Speed Compatibility**: Up to 400 m/min

### Statistical Analysis

#### MSA (Measurement System Analysis)

1. **GR&R Analysis**
   - Repeatability measurement
   - Reproducibility assessment
   - System stability validation

2. **Cpk (Process Capability Index)**
   - Manufacturing capability measurement
   - Quality limit compliance
   - Process optimization

---

## 🚀 Implementation Roadmap

### Phase 1: System Completion

- ✅ Final housing assembly (70% complete)
- ✅ Camera integration
- 🔄 Dataset capture (ongoing with EL Sewedy)
- 🔄 Model training and optimization

### Phase 2: Pilot Testing (EL Sewedy)

- Real production line testing
- Operator training
- Performance validation
- Real-world data collection

### Phase 3: Deployment

- Integration with MES/ERP systems
- Multi-line scaling
- Continuous model updates
- Full production rollout

---

## 💡 Expected Industrial Impact

### For Manufacturers

- **80% reduction** in escaped defects
- **50% lower** inspection labor cost
- **30% increase** in throughput

### For Egyptian Industry

- Localized high-tech QC systems
- Reduced dependency on imported inspection tools
- Support for national automation initiatives
- Enhanced manufacturing competitiveness

---

## 🔬 Technical Standards Compliance

### Quality Standards

- **IEC 60811**: Cable measurement specifications
- **ISO 9001** (Section 8.5.2): Traceability requirements

### Industrial Integration

- **MES/ERP Integration**: Manufacturing Execution System
- **OPC UA**: Machine Vision communication protocol
- **ISA-95**: Manufacturing operations management

---

## 🎥 Media Assets

### Documentation Files

1. **Camera Cable Defect Detection Proposal 26-8-2025.pdf**
   - Project proposal document
   - Technical specifications
   - Research foundation

2. **WhatsApp Video 2025-11-28 at 02.45.12_55bfe5f1.mp4**
   - System demonstration video
   - Hardware prototype showcase

---

## 📚 References

1. **Lenty, B., Kwiek, P., & Sioma, A. (2018)**
   - Quality control automation of electric cables using machine vision
   - SPIE Photonics Applications

2. **Li, S., & Li, J. (2017)**
   - Condition monitoring and diagnosis of power equipment
   - High Voltage, 2(2), 82–91

3. **Ghelani, H. (2023)**
   - Harnessing AI for Visual Inspection
   - International Journal of Advanced Engineering Technologies and Innovations

4. **Massa, L. M., Ferreira, B. G., & Vieira, T. F. (2024)**
   - Real-Time Visual Quality Inspection System for Automotive Cable Manufacturing
   - SBC, SBESC

5. **Kumar, H., Shafiq, M., Kauhaniemi, K., & Elmusrati, M. (2024)**
   - AI-Based Condition Monitoring and Predictive Maintenance of Medium Voltage Cables
   - IEEE CMD

### Technical Documentation

- **OpenCV Documentation**: https://docs.opencv.org/
- **TensorFlow Guide**: https://www.tensorflow.org/guide
- **Intel RealSense Documentation**: https://www.intelrealsense.com/
- **Ultralytics YOLO Documentation**: https://docs.ultralytics.com/

### Internal Resources

- Elsewedy University of Technology – Project Collaboration Notes

---

## 📝 Conclusion

The **Multi-Sensor AI Vision System for Cable Defect Detection** represents a next-generation industrial solution that integrates:

✅ AI and deep learning (YOLOv8)  
✅ Multi-sensor fusion (2D, 3D, thermal)  
✅ Real-world manufacturing data  
✅ Industry collaboration (EL Sewedy Cables)  
✅ Complete software ecosystem  
✅ Robust database design  

### Key Strengths

1. **Multi-modal sensing**: Far superior to traditional single-sensor inspection
2. **Real-time processing**: <2 second cycle time, >20 fps
3. **Complete traceability**: Full database integration
4. **Industry partnership**: Validated with real factory data
5. **Scalable architecture**: Ready for multi-line deployment

### Project Status

- **Hardware**: 70% complete
- **Software**: Dashboard and backend operational
- **Dataset**: Ongoing development with industry partner
- **Testing**: Pilot phase preparation

This system is positioned to deliver a **practical, scalable, and transformative** quality control solution for the cable manufacturing sector, supporting both Egyptian industrial advancement and broader manufacturing excellence.

---

## 📞 Contact & Links

**Institution**: Elsewedy University of Technology  
**Industry Partner**: EL Sewedy Cables R&D Department  
**UI Demo**: https://nadakarram.github.io/cableDefectDashbourd/  
**Video Demo**: [Google Drive Link](https://drive.google.com/file/d/13H49xyRw2o_ikfUxBo5amAr_Zj6b8U9S/view?usp=drive_link)

---

**Document Version**: 1.0  
**Last Updated**: November 2025  
**Maintained By**: Project Team, Elsewedy University of Technology
