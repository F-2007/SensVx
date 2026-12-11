from flask import Blueprint, jsonify, request
from datetime import datetime, timedelta
from models import db
from models.report import Report, ReportType, ReportStatus
from models.inspection import Inspection, InspectionStatus
from models.detection import Detection
from sqlalchemy import func
import json

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/reports', methods=['GET'])
def get_reports():
    """Get list of reports"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    reports = Report.query.order_by(Report.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'reports': [r.to_dict() for r in reports.items],
        'total': reports.total,
        'pages': reports.pages,
        'current_page': page
    })

@reports_bp.route('/reports/<string:report_id>', methods=['GET'])
def get_report(report_id):
    """Get a specific report"""
    report = Report.query.filter_by(report_id=report_id).first_or_404()
    return jsonify(report.to_dict())

@reports_bp.route('/reports/generate', methods=['POST'])
def generate_report():
    """Generate a new report"""
    data = request.json
    report_type_str = data.get('type', 'daily')
    start_date_str = data.get('start_date')
    end_date_str = data.get('end_date')
    
    # Parse report type
    try:
        report_type = ReportType[report_type_str.upper()]
    except KeyError:
        report_type = ReportType.CUSTOM
    
    # Parse dates
    if start_date_str:
        start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
    else:
        start_date = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    if end_date_str:
        end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
    else:
        end_date = datetime.utcnow()
    
    # Adjust dates based on report type
    if report_type == ReportType.DAILY:
        start_date = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = datetime.utcnow()
    elif report_type == ReportType.WEEKLY:
        start_date = datetime.utcnow() - timedelta(days=7)
        end_date = datetime.utcnow()
    elif report_type == ReportType.MONTHLY:
        start_date = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end_date = datetime.utcnow()
    
    # Generate report ID
    report_id = f"RPT-{datetime.utcnow().strftime('%Y')}-{Report.query.count() + 1:03d}"
    
    # Create report record
    report = Report(
        report_id=report_id,
        report_type=report_type,
        status=ReportStatus.GENERATING,
        start_date=start_date,
        end_date=end_date
    )
    db.session.add(report)
    db.session.commit()
    
    try:
        # Calculate statistics
        inspections = Inspection.query.filter(
            Inspection.created_at >= start_date,
            Inspection.created_at <= end_date,
            Inspection.status == InspectionStatus.COMPLETED
        ).all()
        
        total_inspections = len(inspections)
        inspection_ids = [i.id for i in inspections]
        
        total_defects = Detection.query.filter(
            Detection.inspection_id.in_(inspection_ids)
        ).count()
        
        # Defects by type
        defects_by_type = db.session.query(
            Detection.defect_class,
            func.count(Detection.id).label('count')
        ).filter(
            Detection.inspection_id.in_(inspection_ids)
        ).group_by(Detection.defect_class).all()
        
        defects_dict = {d.defect_class: d.count for d in defects_by_type}
        
        # Quality rate
        inspections_with_defects = db.session.query(func.count(func.distinct(Detection.inspection_id))).filter(
            Detection.inspection_id.in_(inspection_ids)
        ).scalar()
        quality_rate = ((total_inspections - inspections_with_defects) / total_inspections * 100) if total_inspections > 0 else 100
        
        # Update report
        report.total_inspections = total_inspections
        report.total_defects = total_defects
        report.defects_by_type = json.dumps(defects_dict)
        report.summary_data = json.dumps({
            'total_inspections': total_inspections,
            'total_defects': total_defects,
            'quality_rate': round(quality_rate, 1),
            'defects_by_type': defects_dict
        })
        report.status = ReportStatus.COMPLETED
        report.generated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'report_id': report_id,
            'message': 'Report generated successfully',
            'report': report.to_dict()
        })
    
    except Exception as e:
        report.status = ReportStatus.FAILED
        db.session.commit()
        return jsonify({'error': str(e)}), 500

