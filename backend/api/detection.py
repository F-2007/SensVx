from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
import cv2
import numpy as np
from PIL import Image
import base64
from io import BytesIO
from datetime import datetime
import time
import json
from config import Config
from models import db
from models.inspection import Inspection, InspectionStatus
from models.detection import Detection, DefectSeverity
from models.media_file import MediaFile
from models.yolo_model import YOLOModel

detection_bp = Blueprint('detection', __name__)

# Initialize model at module load time (singleton pattern)
# This ensures the model is loaded once and reused for all requests
print("[INFO] Initializing YOLO model...")
yolo_model = YOLOModel()
print("[INFO] YOLO model initialized successfully")

# Defect class mapping from data.yaml
DEFECT_CLASSES = {
    0: 'Patches',
    1: 'Pitted_surface',
    2: 'Scratch'
}

# Severity mapping based on defect type and confidence
def get_severity(defect_class, confidence):
    """Determine severity based on defect type and confidence"""
    if defect_class == 'Pitted_surface' and confidence > 0.8:
        return DefectSeverity.CRITICAL
    elif defect_class == 'Scratch' and confidence > 0.7:
        return DefectSeverity.HIGH
    elif defect_class == 'Patches' and confidence > 0.6:
        return DefectSeverity.MEDIUM
    elif confidence > 0.9:
        return DefectSeverity.HIGH
    elif confidence > 0.7:
        return DefectSeverity.MEDIUM
    else:
        return DefectSeverity.LOW

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@detection_bp.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and detection"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    cable_id = request.form.get('cable_id', None)
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    # Create inspection record
    inspection = Inspection(
        cable_id=cable_id,
        inspection_type='image' if file.filename.lower().endswith(('.png', '.jpg', '.jpeg')) else 'video',
        status=InspectionStatus.PROCESSING,
        original_filename=file.filename,
        file_size=len(file.read()),
        file_type=file.content_type
    )
    file.seek(0)  # Reset file pointer
    
    db.session.add(inspection)
    db.session.commit()
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{inspection.id}_{timestamp}_{filename}"
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Update inspection with file path
        inspection.file_path = filepath
        db.session.commit()
        
        # Determine file type
        file_ext = filename.rsplit('.', 1)[1].lower()
        is_image = file_ext in ['png', 'jpg', 'jpeg']
        
        start_time = time.time()
        
        if is_image:
            # Process image
            result = yolo_model.predict_image(filepath)
            annotated_img = result.plot()
            
            # Extract detection data
            detections_list = []
            if result.boxes is not None and len(result.boxes) > 0:
                for box in result.boxes:
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    bbox = box.xyxy[0].cpu().numpy()
                    
                    defect_class = DEFECT_CLASSES.get(cls_id, f'Class_{cls_id}')
                    severity = get_severity(defect_class, conf)
                    
                    # Create detection record
                    detection = Detection(
                        inspection_id=inspection.id,
                        defect_class=defect_class,
                        confidence=conf,
                        bbox_x1=float(bbox[0]),
                        bbox_y1=float(bbox[1]),
                        bbox_x2=float(bbox[2]),
                        bbox_y2=float(bbox[3]),
                        severity=severity
                    )
                    db.session.add(detection)
                    detections_list.append(detection)
            
            # Update inspection
            inspection.total_defects = len(detections_list)
            inspection.processing_time = time.time() - start_time
            inspection.status = InspectionStatus.COMPLETED
            inspection.completed_at = datetime.utcnow()
            
            # Save result image
            result_filename = f"result_{inspection.id}_{timestamp}.jpg"
            result_path = os.path.join(Config.RESULTS_FOLDER, 'images', result_filename)
            cv2.imwrite(result_path, annotated_img)
            inspection.result_image_path = result_path
            
            db.session.commit()
            
            # Convert to base64 for frontend
            img_pil = Image.fromarray(cv2.cvtColor(annotated_img, cv2.COLOR_BGR2RGB))
            buffered = BytesIO()
            img_pil.save(buffered, format="JPEG")
            img_str = base64.b64encode(buffered.getvalue()).decode()
            
            return jsonify({
                'success': True,
                'inspection_id': inspection.id,
                'type': 'image',
                'image': f"data:image/jpeg;base64,{img_str}",
                'detections': [d.to_dict() for d in detections_list],
                'result_path': f"/api/results/images/{result_filename}",
                'processing_time': inspection.processing_time
            })
        else:
            # Process video
            result = yolo_model.predict_video(filepath, save=True, save_dir=str(Config.RESULTS_FOLDER / 'videos'))
            
            # Get output video path
            output_dir = Config.RESULTS_FOLDER / 'videos'
            output_files = list(output_dir.glob("*.mp4"))
            
            result_filename = None
            if output_files:
                latest_output = max(output_files, key=os.path.getmtime)
                result_filename = f"result_{inspection.id}_{timestamp}.mp4"
                result_path = Config.RESULTS_FOLDER / 'videos' / result_filename
                os.rename(str(latest_output), str(result_path))
                inspection.result_video_path = str(result_path)
            
            # Update inspection
            inspection.processing_time = time.time() - start_time
            inspection.status = InspectionStatus.COMPLETED
            inspection.completed_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'success': True,
                'inspection_id': inspection.id,
                'type': 'video',
                'message': 'Video processed successfully',
                'result_path': f"/api/results/videos/{result_filename}" if result_filename else None,
                'processing_time': inspection.processing_time
            })
    
    except Exception as e:
        inspection.status = InspectionStatus.FAILED
        db.session.commit()
        return jsonify({'error': str(e)}), 500

@detection_bp.route('/detect_frame', methods=['POST'])
def detect_frame():
    """Detect on a single frame (for camera feed) with auto-save on detection"""
    if 'frame' not in request.files:
        return jsonify({'error': 'No frame provided'}), 400
    
    file = request.files['frame']
    cable_id = request.form.get('cable_id', None)
    auto_save = request.form.get('auto_save', 'false').lower() == 'true'
    
    # Read image from request
    img_bytes = file.read()
    nparr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if frame is None:
        return jsonify({'error': 'Invalid image'}), 400
    
    try:
        result = yolo_model.predict_frame(frame)
        annotated_frame = result.plot()
        
        # Convert to base64
        img_pil = Image.fromarray(cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB))
        buffered = BytesIO()
        img_pil.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        
        # Extract detections
        detections = []
        has_defects = False
        inspection_id = None
        
        if result.boxes is not None and len(result.boxes) > 0:
            has_defects = True
            
            # If auto_save is enabled and defects found, save to database
            if auto_save:
                timestamp = datetime.now()
                inspection = Inspection(
                    cable_id=cable_id,
                    inspection_type='camera',
                    status=InspectionStatus.COMPLETED,
                    original_filename=f'live_frame_{timestamp.strftime("%Y%m%d_%H%M%S")}.jpg',
                    file_size=len(img_bytes),
                    file_type='image/jpeg',
                    total_defects=len(result.boxes),
                    completed_at=timestamp
                )
                db.session.add(inspection)
                db.session.flush()  # Get inspection ID
                inspection_id = inspection.id
                
                # Save frame to disk
                frame_filename = f"live_{inspection.id}_{timestamp.strftime('%Y%m%d_%H%M%S')}.jpg"
                frame_path = os.path.join(Config.RESULTS_FOLDER, 'images', frame_filename)
                cv2.imwrite(frame_path, annotated_frame)
                inspection.result_image_path = frame_path
                
            # Process each detection
            frame_height, frame_width = frame.shape[:2]
            for idx, box in enumerate(result.boxes):
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                bbox = box.xyxy[0].cpu().numpy()
                
                defect_class = DEFECT_CLASSES.get(cls_id, f'Class_{cls_id}')
                severity = get_severity(defect_class, conf)
                
                # Calculate location on cable (using bbox center Y position as proxy for cable position)
                # Assuming cable runs horizontally, Y position indicates position along cable
                bbox_center_y = (bbox[1] + bbox[3]) / 2
                # Normalize to 0-1, then scale to cm (assuming frame represents ~200cm of cable)
                location_cm = (bbox_center_y / frame_height) * 200
                
                detection_data = {
                    'class': defect_class,
                    'confidence': round(conf * 100, 2),
                    'bbox': bbox.tolist(),
                    'severity': severity.value if severity else None,
                    'location_cm': round(location_cm, 2)
                }
                
                # Save detection to database if auto_save enabled
                if auto_save and inspection_id:
                    detection = Detection(
                        inspection_id=inspection_id,
                        defect_class=defect_class,
                        confidence=conf,
                        bbox_x1=float(bbox[0] / frame_width),  # Normalize
                        bbox_y1=float(bbox[1] / frame_height),
                        bbox_x2=float(bbox[2] / frame_width),
                        bbox_y2=float(bbox[3] / frame_height),
                        severity=severity,
                        distance_meters=round(location_cm / 100.0, 3),
                        detected_at=timestamp
                    )
                    db.session.add(detection)
                
                detections.append(detection_data)
            
            # Commit all detections if auto_save enabled
            if auto_save:
                db.session.commit()
        
        return jsonify({
            'success': True,
            'image': f"data:image/jpeg;base64,{img_str}",
            'detections': detections,
            'has_defects': has_defects,
            'inspection_id': inspection_id,
            'saved': auto_save and has_defects
        })
    
    except Exception as e:
        if inspection_id:
            db.session.rollback()
        return jsonify({'error': str(e)}), 500

@detection_bp.route('/results/<path:filename>')
def get_result(filename):
    """Serve result images/videos"""
    result_path = os.path.join(Config.RESULTS_FOLDER, filename)
    if os.path.exists(result_path):
        return send_file(result_path)
    return jsonify({'error': 'File not found'}), 404

@detection_bp.route('/inspections', methods=['GET'])
def get_inspections():
    """Get list of inspections"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    inspections = Inspection.query.order_by(Inspection.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'inspections': [i.to_dict() for i in inspections.items],
        'total': inspections.total,
        'pages': inspections.pages,
        'current_page': page
    })

@detection_bp.route('/inspections/<int:inspection_id>', methods=['GET'])
def get_inspection(inspection_id):
    """Get a specific inspection"""
    inspection = Inspection.query.get_or_404(inspection_id)
    return jsonify(inspection.to_dict())

@detection_bp.route('/save_annotation', methods=['POST'])
def save_annotation():
    """Save image and YOLO format annotations for training"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    if 'annotations' not in request.form:
        return jsonify({'error': 'No annotations provided'}), 400
    
    try:
        # Get image file
        image_file = request.files['image']
        annotations_json = request.form.get('annotations')
        annotations = json.loads(annotations_json)
        
        if not annotations:
            return jsonify({'error': 'No bounding boxes to save'}), 400
        
        # Create train directories if they don't exist
        from config import BASE_DIR
        train_images_dir = str(BASE_DIR / 'train' / 'images')
        train_labels_dir = str(BASE_DIR / 'train' / 'labels')
        os.makedirs(train_images_dir, exist_ok=True)
        os.makedirs(train_labels_dir, exist_ok=True)
        
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        image_filename = f"annotation_{timestamp}.jpg"
        label_filename = f"annotation_{timestamp}.txt"
        
        image_path = os.path.join(train_images_dir, image_filename)
        label_path = os.path.join(train_labels_dir, label_filename)
        
        # Save image
        image_file.save(image_path)
        
        # Save annotations in YOLO format
        with open(label_path, 'w') as f:
            for annotation in annotations:
                f.write(annotation + '\n')
        
        return jsonify({
            'success': True,
            'image_filename': image_filename,
            'label_filename': label_filename,
            'image_path': image_path,
            'label_path': label_path,
            'num_boxes': len(annotations)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

