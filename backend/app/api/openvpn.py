from flask import jsonify, current_app
from flask_jwt_extended import jwt_required
from app.api import api_bp
from app.services.openvpn_service import (
    get_openvpn_status, control_openvpn_service
)


@api_bp.route('/openvpn/status', methods=['GET'])
@jwt_required()
def get_status():
    """Get OpenVPN service status."""
    try:
        status = get_openvpn_status()
        return jsonify(status), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/openvpn/start', methods=['POST'])
@jwt_required()
def start_service():
    """Start OpenVPN service."""
    try:
        result = control_openvpn_service('start')
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/openvpn/stop', methods=['POST'])
@jwt_required()
def stop_service():
    """Stop OpenVPN service."""
    try:
        result = control_openvpn_service('stop')
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/openvpn/restart', methods=['POST'])
@jwt_required()
def restart_service():
    """Restart OpenVPN service."""
    try:
        result = control_openvpn_service('restart')
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'ok', 'service': 'OpenVPN Manager'}), 200
