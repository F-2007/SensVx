"""
Live Camera API
Handles real-time camera feed detection with automatic database saving
"""

from flask import Blueprint, request, jsonify, Response
import cv2
import numpy as np
from PIL import Image
import base64
from io import BytesIO
from datetime import datetime
import time
import uuid
from config import Config
from models import db
from models.user import User
from models.cable import Cable
from models.defect_type import DefectType
from models.inspection import Inspection, InspectionStatus
from models.detection import Detection, DefectSeverity
from models.yolo_model import YOLOModel

camera_bp = Blueprint('camera', __name__)

# Initialize YOLO model
yolo_model = YOLOModel()

# Global camera session storage
camera_sessions = {}

# Defect class mapping
DEFECT_CLASSES = {
    0: 'Patches',
    1: 'Pitted_surface',
    2: 'Scratch'
}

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

@camera_bp.route('/camera/start', methods=['POST'])
def start_camera():
    """Start a new camera inspection session"""
    data = request.get_json() or {}
    
    cable_id = data.get('cable_id')  # Can be cable serial number or ID
    user_id = data.get('user_id')
    auto_save = data.get('auto_save', True)
    
    # Generate unique session ID
    session_id = str(uuid.uuid4())
    
    # Find cable if cable_id provided
    cable = None
    if cable_id:
        # Try to find by ID or serial number
        if isinstance(cable_id, int):
            cable = Cable.query.get(cable_id)
        else:
            cable = Cable.query.filter_by(serial_number=cable_id).first()
    
    # Create session info
    camera_sessions[session_id] = {
        'session_id': session_id,
        'cable_id': cable.id if cable else None,
        'user_id': user_id,
        'auto_save': auto_save,
        'started_at': datetime.utcnow(),
        'frame_count': 0,
        'detection_count': 0,
        'is_active': True
    }
    
    return jsonify({
        'success': True,
        'session_id': session_id,
        'cable': cable.to_dict() if cable else None,
        'auto_save': auto_save,
        'message': 'Camera session started successfully'
    })

@camera_bp.route('/camera/stop', methods=['POST'])
def stop_camera():
    """Stop an active camera session"""
    data = request.get_json() or {}
    session_id = data.get('session_id')
    
    if not session_id or session_id not in camera_sessions:
        return jsonify({'error': 'Invalid session ID'}), 400
    
    session = camera_sessions[session_id]
    session['is_active'] = False
    session['ended_at'] = datetime.utcnow()
    
    # Calculate session duration
    duration = (session['ended_at'] - session['started_at']).total_seconds()
    
    return jsonify({
        'success': True,
        'session_id': session_id,
        'frames_processed': session['frame_count'],
        'detections_saved': session['detection_count'],
        'duration_seconds': duration,
        'message': 'Camera session stopped successfully'
    })

@camera_bp.route('/camera/status', methods=['GET'])
def camera_status():
    """Get status of all active camera sessions"""
    active_sessions = {
        sid: {
            'session_id': s['session_id'],
            'cable_id': s['cable_id'],
            'auto_save': s['auto_save'],
            'started_at': s['started_at'].isoformat(),
            'frame_count': s['frame_count'],
            'detection_count': s['detection_count'],
            'is_active': s['is_active']
        }
        for sid, s in camera_sessions.items() if s.get('is_active', False)
    }
    
    return jsonify({
        'active_sessions': list(active_sessions.values()),
        'session_count': len(active_sessions)
    })

@camera_bp.route('/camera/detect', methods=['POST'])
def detect_camera_frame():
    """
    Detect defects on camera frame with automatic database saving
    This is the main endpoint for live camera detection
    """
    if 'frame' not in request.files:
        return jsonify({'error': 'No frame provided'}), 400
    
    file = request.files['frame']
    session_id = request.form.get('session_id')
    
    # Validate session
    if not session_id or session_id not in camera_sessions:
        return jsonify({'error': 'Invalid or missing session_id'}), 400
    
    session = camera_sessions[session_id]
    
    if not session.get('is_active', False):
        return jsonify({'error': 'Session is not active'}), 400
    
    # Read image from request
    img_bytes = file.read()
    nparr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if frame is None:
        return jsonify({'error': 'Invalid image'}), 400
    
    try:
        # Increment frame counter
        session['frame_count'] += 1
        frame_number = session['frame_count']
        
        # Run YOLO detection
        result = yolo_model.predict_frame(frame)
        annotated_frame = result.plot()
        
        # Convert to base64 for frontend
        img_pil = Image.fromarray(cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB))
        buffered = BytesIO()
        img_pil.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        
        # Extract detections
        detections_data = []
        has_defects = False
        inspection_id = None
        
        if result.boxes is not None and len(result.boxes) > 0:
            has_defects = True
            
            # Auto-save to database if enabled
            if session['auto_save']:
                timestamp = datetime.utcnow()
                
                # Create inspection record
                inspection = Inspection(
                    user_id=session.get('user_id'),
                    cable_id=session.get('cable_id'),
                    session_id=session_id,
                    inspection_type='camera',
                    status=InspectionStatus.COMPLETED,
                    original_filename=f'live_frame_{frame_number}_{timestamp.strftime("%Y%m%d_%H%M%S")}.jpg',
                    file_size=len(img_bytes),
                    file_type='image/jpeg',
                    total_defects=len(result.boxes),
                    completed_at=timestamp,
                    quality_status='FAIL'  # Mark as FAIL if defects found
                )
                db.session.add(inspection)
                db.session.flush()  # Get inspection ID
                inspection_id = inspection.id
                
                # Save annotated frame to disk
                import os
                frame_filename = f"live_{inspection.id}_{timestamp.strftime('%Y%m%d_%H%M%S')}.jpg"
                frame_path = os.path.join(Config.RESULTS_FOLDER, 'images', frame_filename)
                cv2.imwrite(frame_path, annotated_frame)
                inspection.result_image_path = frame_path
                
                # Increment session detection counter
                session['detection_count'] += 1
            
            # Process each detection
            frame_height, frame_width = frame.shape[:2]
            for idx, box in enumerate(result.boxes):
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                bbox = box.xyxy[0].cpu().numpy()
                
                defect_class = DEFECT_CLASSES.get(cls_id, f'Class_{cls_id}')
                severity = get_severity(defect_class, conf)
                
                # Find defect type in database
                defect_type = DefectType.query.filter_by(name=defect_class).first()
                
                # Calculate distance along cable (assuming cable runs horizontally)
                bbox_center_y = (bbox[1] + bbox[3]) / 2
                # Normalize to meters (assuming frame represents ~2 meters of cable)
                distance_meters = (bbox_center_y / frame_height) * 2.0
                
                detection_data = {
                    'class': defect_class,
                    'confidence': round(conf * 100, 2),
                    'bbox': bbox.tolist(),
                    'severity': severity.value if severity else None,
                    'distance_meters': round(distance_meters, 3),
                    'frame_number': frame_number
                }
                
                # Save detection to database if auto_save enabled
                if session['auto_save'] and inspection_id:
                    detection = Detection(
                        inspection_id=inspection_id,
                        defect_type_id=defect_type.id if defect_type else None,
                        defect_class=defect_class,
                        frame_number=frame_number,
                        confidence=conf,
                        bbox_x1=float(bbox[0] / frame_width),  # Normalize
                        bbox_y1=float(bbox[1] / frame_height),
                        bbox_x2=float(bbox[2] / frame_width),
                        bbox_y2=float(bbox[3] / frame_height),
                        severity=severity,
                        distance_meters=distance_meters,
                        detected_at=timestamp
                    )
                    db.session.add(detection)
                
                detections_data.append(detection_data)
            
            # Commit all detections if auto_save enabled
            if session['auto_save']:
                db.session.commit()
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'frame_number': frame_number,
            'image': f"data:image/jpeg;base64,{img_str}",
            'detections': detections_data,
            'has_defects': has_defects,
            'inspection_id': inspection_id,
            'saved_to_db': session['auto_save'] and has_defects
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@camera_bp.route('/camera/session/<session_id>/stats', methods=['GET'])
def session_stats(session_id):
    """Get statistics for a camera session"""
    if session_id not in camera_sessions:
        return jsonify({'error': 'Session not found'}), 404
    
    session = camera_sessions[session_id]
    
    # Query database for session inspections
    inspections = Inspection.query.filter_by(session_id=session_id).all()
    total_detections = sum(i.total_defects for i in inspections)
    
    # Get defect breakdown by class
    detections = Detection.query.join(Inspection).filter(
        Inspection.session_id == session_id
    ).all()
    
    defect_breakdown = {}
    for detection in detections:
        defect_class = detection.defect_class
        if defect_class not in defect_breakdown:
            defect_breakdown[defect_class] = 0
        defect_breakdown[defect_class] += 1
    
    return jsonify({
        'session_id': session_id,
        'started_at': session['started_at'].isoformat(),
        'is_active': session.get('is_active', False),
        'frames_processed': session['frame_count'],
        'inspections_saved': len(inspections),
        'total_detections': total_detections,
        'defect_breakdown': defect_breakdown
    })
