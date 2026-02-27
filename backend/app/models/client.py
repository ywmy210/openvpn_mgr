from app import db
from datetime import datetime


class Client(db.Model):
    """Client model for VPN clients."""
    
    __tablename__ = 'clients'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    email = db.Column(db.String(120), nullable=True)
    server_id = db.Column(db.Integer, db.ForeignKey('servers.id'), nullable=False)
    fixed_ip = db.Column(db.String(45), nullable=True)
    has_certificate = db.Column(db.Boolean, default=False)
    cert_generated_at = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'server_id': self.server_id,
            'server_name': self.server.name if self.server else None,
            'fixed_ip': self.fixed_ip,
            'has_certificate': self.has_certificate,
            'cert_generated_at': self.cert_generated_at.isoformat() if self.cert_generated_at else None,
            'is_active': self.is_active,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
