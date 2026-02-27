#!/bin/bash

# OpenVPN Manager Deployment Script
# This script helps deploy the Flask backend and Vue 3 frontend with Nginx reverse proxy

set -e

echo "=========================================="
echo "OpenVPN Manager Deployment Script"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
PROJECT_DIR="/opt/openvpn_mgr"
FRONTEND_BUILD_DIR="$PROJECT_DIR/frontend/ovpnmanager"
NGINX_SITE_CONF="/etc/nginx/sites-available/openvpn_manager"
NGINX_SITE_LINK="/etc/nginx/sites-enabled/openvpn_manager"
BACKEND_DIR="$PROJECT_DIR/backend"
BACKEND_VENV="$BACKEND_DIR/.venv"
SYSTEMD_SERVICE_NAME="openvpn-manager"
SYSTEMD_SERVICE_FILE="/etc/systemd/system/${SYSTEMD_SERVICE_NAME}.service"

# Functions
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check if running as root
if [ "$EUID" -eq 0 ];  then
    print_error "Please do not run this script as root. Use sudo when needed."
    exit 1
fi

echo "Step 1: Build Frontend"
echo "------------------------"
cd "$PROJECT_DIR/frontend"
npm run build
print_success "Frontend built successfully"

echo ""
echo "Step 2: Setup Backend Virtual Environment"
echo "-----------------------------------------"
if [ ! -d "$BACKEND_VENV" ]; then
    print_warning "Virtual environment not found. Creating one..."
    cd "$BACKEND_DIR"
    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    print_success "Virtual environment created and dependencies installed"
else
    print_success "Virtual environment already exists"
fi

echo ""
echo "Step 3: Configure Nginx"
echo "-----------------------"
if [ -f "$PROJECT_DIR/docs/nginx.conf" ]; then
    sudo cp "$PROJECT_DIR/docs/nginx.conf" "$NGINX_SITE_CONF"
    sudo ln -sf "$NGINX_SITE_CONF" "$NGINX_SITE_LINK"
    print_success "Nginx configuration installed"
else
    print_error "Nginx configuration not found at $PROJECT_DIR/docs/nginx.conf"
    exit 1
fi

echo ""
echo "Step 4: Install Systemd Service"
echo "--------------------------------"
if [ -f "$PROJECT_DIR/docs/openvpn-manager.service" ]; then
    sudo cp "$PROJECT_DIR/docs/openvpn-manager.service" "$SYSTEMD_SERVICE_FILE"
    sudo systemctl daemon-reload
    sudo systemctl enable "$SYSTEMD_SERVICE_NAME"
    print_success "Systemd service installed and enabled"
else
    print_error "Systemd service file not found at $PROJECT_DIR/docs/openvpn-manager.service"
    exit 1
fi

echo ""
echo "Step 5: Test Nginx Configuration"
echo "--------------------------------"
sudo nginx -t
print_success "Nginx configuration is valid"

echo ""
echo "Step 6: Start Services"
echo "----------------------"

# Stop existing services if running
sudo systemctl stop "$SYSTEMD_SERVICE_NAME" 2>/dev/null || true
sudo systemctl stop nginx 2>/dev/null || true

# Start backend service
sudo systemctl start "$SYSTEMD_SERVICE_NAME"
sleep 2
if systemctl is-active --quiet "$SYSTEMD_SERVICE_NAME"; then
    print_success "Backend service started"
else
    print_error "Failed to start backend service"
    echo "Check logs with: sudo journalctl -u $SYSTEMD_SERVICE_NAME -n 50"
    exit 1
fi

# Start Nginx
sudo systemctl start nginx
sleep 1
if systemctl is-active --quiet nginx; then
    print_success "Nginx started successfully"
else
    print_error "Failed to start Nginx"
    exit 1
fi

echo ""
echo "=========================================="
print_success "Deployment Complete!"
echo "=========================================="
echo ""
echo "Access the application:"
echo "  Frontend: http://localhost/ovpnmanager/"
echo "  Backend API: http://localhost/api"
echo "  Health Check: http://localhost/health"
echo ""
echo "Default credentials:"
echo "  Username: admin"
echo "  Password: admin456"
echo ""
echo "Service Management:"
echo "  Start backend:   sudo systemctl start $SYSTEMD_SERVICE_NAME"
echo "  Stop backend:    sudo systemctl stop $SYSTEMD_SERVICE_NAME"
echo "  Restart backend: sudo systemctl restart $SYSTEMD_SERVICE_NAME"
echo "  Backend status:  sudo systemctl status $SYSTEMD_SERVICE_NAME"
echo "  Backend logs:    sudo journalctl -u $SYSTEMD_SERVICE_NAME -f"
echo ""
echo "  Start nginx:     sudo systemctl start nginx"
echo "  Stop nginx:      sudo systemctl stop nginx"
echo "  Restart nginx:   sudo systemctl restart nginx"
echo ""
echo "Files:"
echo "  Project dir:     $PROJECT_DIR"
echo "  Backend env:     $BACKEND_DIR/.env"
echo "  Nginx config:    $NGINX_SITE_CONF"
echo "  Service file:    $SYSTEMD_SERVICE_FILE"
echo ""
