from app import db
from datetime import datetime


class Log(db.Model):
    """Log model for audit logging."""
    
    __tablename__ = 'logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False, index=True)
    target_type = db.Column(db.String(50), nullable=True)  # e.g., 'client', 'server', 'user'
    target_id = db.Column(db.Integer, nullable=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=True)
    details = db.Column(db.Text, nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = db.relationship('User', backref='logs', lazy=True)
    client = db.relationship('Client', backref='logs', lazy=True)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else None,
            'action': self.action,
            'target_type': self.target_type,
            'target_id': self.target_id,
            'client_id': self.client_id,
            'client_name': self.client.name if self.client else None,
            'details': self.details,
            'ip_address': self.ip_address,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


def create_log(user_id, action, target_type=None, target_id=None, client_id=None, details=None, ip_address=None):
    """Create a new log entry."""
    log = Log(
        user_id=user_id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        client_id=client_id,
        details=details,
        ip_address=ip_address
    )
    db.session.add(log)
    db.session.commit()
    return log
