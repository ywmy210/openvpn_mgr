from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.log import Log
from app.api import api_bp
from datetime import datetime


@api_bp.route('/logs/audit', methods=['GET'])
@jwt_required()
def get_audit_logs():
    """Get audit logs with filtering."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Log.query
    
    # Filter by action type
    action = request.args.get('action')
    if action:
        query = query.filter_by(action=action)
    
    # Filter by user
    user_id = request.args.get('user_id')
    if user_id:
        query = query.filter_by(user_id=user_id)
    
    # Filter by date range
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    if start_date:
        query = query.filter(Log.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        query = query.filter(Log.created_at <= datetime.fromisoformat(end_date))
    
    # Filter by client
    client_id = request.args.get('client_id')
    if client_id:
        query = query.filter_by(client_id=client_id)
    
    pagination = query.order_by(Log.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    logs = [log.to_dict() for log in pagination.items]
    
    return jsonify({
        'items': logs,
        'total': pagination.total,
        'page': page,
        'pages': pagination.pages
    }), 200
