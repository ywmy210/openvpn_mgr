from flask import request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models.server import Server
from app.api import api_bp


@api_bp.route('/servers', methods=['GET'])
@jwt_required()
def get_servers():
    """Get all servers."""
    servers = Server.query.all()
    return jsonify([server.to_dict() for server in servers]), 200


@api_bp.route('/servers/<int:server_id>', methods=['GET'])
@jwt_required()
def get_server(server_id):
    """Get server by ID."""
    server = Server.query.get_or_404(server_id)
    return jsonify(server.to_dict()), 200


@api_bp.route('/servers', methods=['POST'])
@jwt_required()
def create_server():
    """Create a new server."""
    data = request.get_json()
    
    if not data.get('name') or not data.get('protocol') or not data.get('port'):
        return jsonify({'error': 'Name, protocol, and port are required'}), 400
    
    server = Server(
        name=data['name'],
        protocol=data['protocol'],
        port=data['port'],
        description=data.get('description'),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(server)
    db.session.commit()
    
    return jsonify(server.to_dict()), 201


@api_bp.route('/servers/<int:server_id>', methods=['PATCH'])
@jwt_required()
def update_server(server_id):
    """Update server."""
    server = Server.query.get_or_404(server_id)
    data = request.get_json()
    
    if 'name' in data:
        server.name = data['name']
    if 'protocol' in data:
        server.protocol = data['protocol']
    if 'port' in data:
        server.port = data['port']
    if 'description' in data:
        server.description = data['description']
    if 'is_active' in data:
        server.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify(server.to_dict()), 200


@api_bp.route('/servers/<int:server_id>', methods=['DELETE'])
@jwt_required()
def delete_server(server_id):
    """Delete server."""
    server = Server.query.get_or_404(server_id)
    db.session.delete(server)
    db.session.commit()
    
    return jsonify({'message': 'Server deleted successfully'}), 200
