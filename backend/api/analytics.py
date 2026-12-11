from flask import Blueprint, jsonify, request
from datetime import datetime, timedelta
from models import db
from models.inspection import Inspection, InspectionStatus
from models.detection import Detection
from sqlalchemy import func, extract
import json

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get dashboard statistics"""
    # Total inspections
    total_inspections = Inspection.query.filter(
        Inspection.status == InspectionStatus.COMPLETED
    ).count()
    
    # Total defects detected
    total_defects = Detection.query.count()
    
    # Quality rate (inspections with no defects / total inspections)
    inspections_with_defects = db.session.query(func.count(func.distinct(Detection.inspection_id))).scalar()
    quality_rate = ((total_inspections - inspections_with_defects) / total_inspections * 100) if total_inspections > 0 else 100
    
    # Recent inspections (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_inspections = Inspection.query.filter(
        Inspection.created_at >= week_ago,
        Inspection.status == InspectionStatus.COMPLETED
    ).count()
    
    # Defects in last week
    recent_defects = db.session.query(Detection).join(Inspection).filter(
        Inspection.created_at >= week_ago
    ).count()
    
    return jsonify({
        'total_inspections': total_inspections,
        'defects_detected': total_defects,
        'quality_rate': round(quality_rate, 1),
        'system_status': 'Active',
        'recent_inspections': recent_inspections,
        'recent_defects': recent_defects
    })

@analytics_bp.route('/analytics', methods=['GET'])
def get_analytics():
    """Get analytics data for charts"""
    # Get date range (default to last 6 months)
    months_back = request.args.get('months', 6, type=int)
    start_date = datetime.utcnow() - timedelta(days=months_back * 30)
    
    # Trend data - inspections and defects by month
    inspections_by_month = db.session.query(
        extract('year', Inspection.created_at).label('year'),
        extract('month', Inspection.created_at).label('month'),
        func.count(Inspection.id).label('count')
    ).filter(
        Inspection.created_at >= start_date,
        Inspection.status == InspectionStatus.COMPLETED
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    defects_by_month = db.session.query(
        extract('year', Inspection.created_at).label('year'),
        extract('month', Inspection.created_at).label('month'),
        func.count(Detection.id).label('count')
    ).join(Inspection).filter(
        Inspection.created_at >= start_date
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    # Format trend data
    month_labels = []
    inspection_counts = []
    defect_counts = []
    
    for insp in inspections_by_month:
        month_labels.append(f"{int(insp.month)}/{int(insp.year)}")
        inspection_counts.append(insp.count)
    
    # Match defects to months
    defect_dict = {f"{int(d.month)}/{int(d.year)}": d.count for d in defects_by_month}
    for label in month_labels:
        defect_counts.append(defect_dict.get(label, 0))
    
    # Defect distribution by type
    defect_distribution = db.session.query(
        Detection.defect_class,
        func.count(Detection.id).label('count')
    ).group_by(Detection.defect_class).all()
    
    dist_labels = [d.defect_class for d in defect_distribution]
    dist_data = [d.count for d in defect_distribution]
    
    # Defects by type (detailed)
    defects_by_type = {d.defect_class: d.count for d in defect_distribution}
    
    # Severity distribution
    severity_dist = db.session.query(
        Detection.severity,
        func.count(Detection.id).label('count')
    ).group_by(Detection.severity).all()
    
    severity_data = {s.severity.value if s.severity else 'unknown': s.count for s in severity_dist}
    
    return jsonify({
        'trend_data': {
            'labels': month_labels[-6:] if len(month_labels) > 6 else month_labels,
            'inspections': inspection_counts[-6:] if len(inspection_counts) > 6 else inspection_counts,
            'defects': defect_counts[-6:] if len(defect_counts) > 6 else defect_counts
        },
        'distribution': {
            'labels': dist_labels,
            'data': dist_data
        },
        'defects_by_type': defects_by_type,
        'severity_distribution': severity_data
    })

@analytics_bp.route('/performance', methods=['GET'])
def get_performance():
    """Get system performance metrics"""
    # Average processing time
    avg_processing_time = db.session.query(
        func.avg(Inspection.processing_time)
    ).filter(
        Inspection.processing_time.isnot(None)
    ).scalar() or 0
    
    # Total images processed
    total_images = Inspection.query.filter(
        Inspection.inspection_type == 'image',
        Inspection.status == InspectionStatus.COMPLETED
    ).count()
    
    # False positive rate (would need manual verification data)
    # For now, return placeholder
    false_positive_rate = 1.5  # This would come from verified data
    
    # System uptime (would track actual uptime)
    system_uptime = 99.8
    
    return jsonify({
        'avg_processing_time': round(avg_processing_time, 2),
        'total_images_processed': total_images,
        'false_positive_rate': false_positive_rate,
        'system_uptime': system_uptime
    })

