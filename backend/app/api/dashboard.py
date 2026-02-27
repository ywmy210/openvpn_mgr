from flask import jsonify
from flask_jwt_extended import jwt_required
from app.api import api_bp
from app import db
from app.models.client import Client
from app.models.server import Server
from app.models.log import Log


@api_bp.route('/dashboard/stats', methods=['GET'])
@jwt_required()
def dashboard_stats():
    """Get dashboard statistics."""
    total_clients = Client.query.count()
    active_clients = Client.query.filter_by(is_active=True).count()
    total_servers = Server.query.count()
    active_servers = Server.query.filter_by(is_active=True).count()
    
    # Get recent logs
    recent_logs = Log.query.order_by(Log.created_at.desc()).limit(10).all()
    
    return jsonify({
        'total_clients': total_clients,
        'active_clients': active_clients,
        'total_servers': total_servers,
        'active_servers': active_servers,
        'recent_logs': [log.to_dict() for log in recent_logs]
    }), 200
