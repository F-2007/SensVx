from flask import Blueprint, jsonify, request
from datetime import datetime
from models import db
from models.feedback import Feedback

feedback_bp = Blueprint('feedback', __name__)

@feedback_bp.route('/feedback', methods=['POST'])
def submit_feedback():
    """Submit user feedback"""
    data = request.json
    
    user_name = data.get('user_name')
    rating = data.get('rating')
    comments = data.get('comments')
    inspection_id = data.get('inspection_id')
    
    if not user_name or not rating:
        return jsonify({'error': 'Name and rating are required'}), 400
    
    # Validate rating
    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid rating'}), 400
    
    # Create feedback
    feedback = Feedback(
        inspection_id=inspection_id,
        user_name=user_name,
        rating=rating,
        comments=comments
    )
    
    db.session.add(feedback)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Feedback submitted successfully',
        'feedback': feedback.to_dict()
    })

@feedback_bp.route('/feedback', methods=['GET'])
def get_feedback():
    """Get recent feedback"""
    limit = request.args.get('limit', 10, type=int)
    
    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).limit(limit).all()
    
    return jsonify({
        'feedback': [f.to_dict() for f in feedbacks]
    })

