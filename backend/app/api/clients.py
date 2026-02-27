from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.client import Client
from app.models.server import Server
from app.api import api_bp
from datetime import datetime


@api_bp.route('/clients', methods=['GET'])
@jwt_required()
def get_clients():
    """Get all clients."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Client.query
    
    # Filter by server if provided
    server_id = request.args.get('server_id')
    if server_id:
        query = query.filter_by(server_id=server_id)
    
    # Search by name or email
    search = request.args.get('search')
    if search:
        query = query.filter(
            (Client.name.contains(search)) | 
            (Client.email.contains(search))
        )
    
    pagination = query.order_by(Client.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    clients = [client.to_dict() for client in pagination.items]
    
    return jsonify({
        'items': clients,
        'total': pagination.total,
        'page': page,
        'pages': pagination.pages
    }), 200


@api_bp.route('/clients/<int:client_id>', methods=['GET'])
@jwt_required()
def get_client(client_id):
    """Get client by ID."""
    client = Client.query.get_or_404(client_id)
    return jsonify(client.to_dict()), 200


@api_bp.route('/clients', methods=['POST'])
@jwt_required()
def create_client():
    """Create a new client."""
    data = request.get_json()
    
    # Validate required fields
    if not data.get('name') or not data.get('server_id'):
        return jsonify({'error': 'Name and server_id are required'}), 400
    
    # Verify server exists
    server = Server.query.get(data['server_id'])
    if not server:
        return jsonify({'error': 'Server not found'}), 404
    
    client = Client(
        name=data['name'],
        email=data.get('email'),
        server_id=data['server_id'],
        is_active=data.get('is_active', True),
        description=data.get('description')
    )
    
    db.session.add(client)
    db.session.commit()
    
    return jsonify(client.to_dict()), 201


@api_bp.route('/clients/<int:client_id>', methods=['PATCH'])
@jwt_required()
def update_client(client_id):
    """Update client."""
    client = Client.query.get_or_404(client_id)
    data = request.get_json()
    
    if 'name' in data:
        client.name = data['name']
    if 'email' in data:
        client.email = data['email']
    if 'is_active' in data:
        client.is_active = data['is_active']
    if 'description' in data:
        client.description = data['description']
    
    db.session.commit()
    
    return jsonify(client.to_dict()), 200


@api_bp.route('/clients/<int:client_id>', methods=['DELETE'])
@jwt_required()
def delete_client(client_id):
    """Delete client."""
    client = Client.query.get_or_404(client_id)
    db.session.delete(client)
    db.session.commit()
    
    return jsonify({'message': 'Client deleted successfully'}), 200


@api_bp.route('/clients/<int:client_id>/cert', methods=['POST'])
@jwt_required()
def generate_certificate(client_id):
    """Generate certificate for client."""
    from app.services.openvpn_service import generate_client_certificate
    
    client = Client.query.get_or_404(client_id)
    
    try:
        result = generate_client_certificate(client)
        client.has_certificate = True
        client.cert_generated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/clients/<int:client_id>/revoke', methods=['POST'])
@jwt_required()
def revoke_certificate(client_id):
    """Revoke client certificate."""
    from app.services.openvpn_service import revoke_client_certificate
    
    client = Client.query.get_or_404(client_id)
    
    if not client.has_certificate:
        return jsonify({'error': 'Client has no certificate to revoke'}), 400
    
    try:
        revoke_client_certificate(client)
        client.has_certificate = False
        client.cert_generated_at = None
        db.session.commit()
        
        return jsonify({'message': 'Certificate revoked successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/clients/online', methods=['GET'])
@jwt_required()
def get_online_clients():
    """Get online clients from OpenVPN status file."""
    from app.services.openvpn_service import get_online_clients
    
    try:
        online_clients = get_online_clients()
        return jsonify({'items': online_clients}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/clients/<int:client_id>/disconnect', methods=['POST'])
@jwt_required()
def disconnect_client(client_id):
    """Force disconnect a client."""
    from app.services.openvpn_service import disconnect_client
    
    client = Client.query.get_or_404(client_id)
    
    try:
        disconnect_client(client.name)
        return jsonify({'message': 'Client disconnected successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/clients/<int:client_id>/ccd', methods=['PATCH'])
@jwt_required()
def update_ccd(client_id):
    """Update client CCD configuration."""
    from app.services.openvpn_service import write_ccd
    
    client = Client.query.get_or_404(client_id)
    data = request.get_json()
    
    fixed_ip = data.get('fixed_ip')
    
    try:
        write_ccd(client.name, fixed_ip)
        client.fixed_ip = fixed_ip
        db.session.commit()
        
        return jsonify({'message': 'CCD updated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
