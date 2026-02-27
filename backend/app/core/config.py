import os
from datetime import timedelta


class Config:
    """Application configuration."""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///openvpn_manager.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT settings
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', SECRET_KEY)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.environ.get('ACCESS_TOKEN_EXPIRE_MINUTES', 60))
    )
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'
    
    # OpenVPN settings
    OPENVPN_SERVICE_NAME = os.environ.get('OPENVPN_SERVICE_NAME', 'openvpn@server')
    OPENVPN_BASE_PATH = os.environ.get('OPENVPN_BASE_PATH', '/etc/openvpn')
    EASYRSA_PATH = os.environ.get('EASYRSA_PATH', '/etc/openvpn/easy-rsa')
    CCD_PATH = os.environ.get('CCD_PATH', '/etc/openvpn/ccd')
    OPENVPN_STATUS_PATH = os.environ.get('OPENVPN_STATUS_PATH', '/var/log/openvpn/openvpn-status.log')
    OPENVPN_MANAGEMENT_HOST = os.environ.get('OPENVPN_MANAGEMENT_HOST', '127.0.0.1')
    OPENVPN_MANAGEMENT_PORT = int(os.environ.get('OPENVPN_MANAGEMENT_PORT', 7505))
    OPENVPN_CRL_PATH = os.environ.get('OPENVPN_CRL_PATH', '/etc/openvpn/crl.pem')
    OPENVPN_CLIENT_EXPORT_PATH = os.environ.get('OPENVPN_CLIENT_EXPORT_PATH', '/tmp/openvpn_clients')
    TA_KEY_PATH = os.environ.get('TA_KEY_PATH', '/etc/openvpn/ta.key')
    SERVER_CONF_PATH = os.environ.get('SERVER_CONF_PATH', '/etc/openvpn/server.conf')
    
    # Default admin
    DEFAULT_ADMIN_USERNAME = os.environ.get('DEFAULT_ADMIN_USERNAME', 'admin')
    DEFAULT_ADMIN_PASSWORD = os.environ.get('DEFAULT_ADMIN_PASSWORD', 'admin456')


settings = Config()
