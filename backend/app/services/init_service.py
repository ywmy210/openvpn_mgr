"""Initialize default admin user if not exists."""
from app import db
from app.models.user import User


def init_default_admin():
    """Initialize default admin user."""
    from flask import current_app
    
    username = current_app.config['DEFAULT_ADMIN_USERNAME']
    password = current_app.config['DEFAULT_ADMIN_PASSWORD']
    
    # Check if admin already exists
    admin = User.query.filter_by(username=username).first()
    if admin:
        return
    
    # Create admin user
    admin = User(
        username=username,
        email='admin@localhost',
        is_superuser=True,
        is_active=True
    )
    admin.set_password(password)
    
    db.session.add(admin)
    db.session.commit()
    
    print(f"Default admin user created: {username} / {password}")
