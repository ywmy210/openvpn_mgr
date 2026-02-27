#!/bin/bash

# OpenVPN Manager Uninstallation Script
# This script removes OpenVPN Manager services and files

set -e

echo "=========================================="
echo "OpenVPN Manager Uninstallation Script"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
PROJECT_DIR="/opt/openvpn_mgr"
NGINX_SITE_CONF="/etc/nginx/sites-available/openvpn_manager"
NGINX_SITE_LINK="/etc/nginx/sites-enabled/openvpn_manager"
SYSTEMD_SERVICE_NAME="openvpn-manager"
SYSTEMD_SERVICE_FILE="/etc/systemd/system/${SYSTEMD_SERVICE_NAME}.service"
BACKUP_DIR="/opt/openvpn_manager_backup_$(date +%Y%m%d_%H%M%S)"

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

ask_confirm() {
    echo -e "${YELLOW}$1${NC}"
    read -p "Continue? [y/N] " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Operation cancelled."
        exit 0
    fi
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    print_error "Please run this script as root (sudo)."
    exit 1
fi

# Warning
echo -e "${RED}WARNING: This will remove OpenVPN Manager from your system!${NC}"
echo ""
echo "The following will be removed:"
echo "  - Systemd service: $SYSTEMD_SERVICE_NAME"
echo "  - Nginx configuration: $NGINX_SITE_CONF"
echo "  - Project directory: $PROJECT_DIR"
echo ""
echo "Database and configurations will be backed up to: $BACKUP_DIR"
echo ""

ask_confirm "Do you want to proceed with the uninstallation?"

echo ""
echo "Step 1: Stop Services"
echo "---------------------"
systemctl stop "$SYSTEMD_SERVICE_NAME" 2>/dev/null || true
print_success "Backend service stopped"

systemctl stop nginx 2>/dev/null || true
print_success "Nginx stopped"

echo ""
echo "Step 2: Disable Systemd Service"
echo "--------------------------------"
systemctl disable "$SYSTEMD_SERVICE_NAME" 2>/dev/null || true
print_success "Systemd service disabled"

echo ""
echo "Step 3: Backup Database and Configuration"
echo "------------------------------------------"
mkdir -p "$BACKUP_DIR"

if [ -f "$PROJECT_DIR/backend/openvpn_manager.db" ]; then
    cp "$PROJECT_DIR/backend/openvpn_manager.db" "$BACKUP_DIR/"
    print_success "Database backed up"
fi

if [ -f "$PROJECT_DIR/backend/.env" ]; then
    cp "$PROJECT_DIR/backend/.env" "$BACKUP_DIR/"
    print_success "Backend environment backed up"
fi

if [ -f "$PROJECT_DIR/frontend/.env" ]; then
    cp "$PROJECT_DIR/frontend/.env" "$BACKUP_DIR/"
    print_success "Frontend environment backed up"
fi

echo ""
echo "Step 4: Remove Systemd Service"
echo "-------------------------------"
if [ -f "$SYSTEMD_SERVICE_FILE" ]; then
    rm -f "$SYSTEMD_SERVICE_FILE"
    systemctl daemon-reload
    print_success "Systemd service file removed"
else
    print_warning "Systemd service file not found"
fi

echo ""
echo "Step 5: Remove Nginx Configuration"
echo "-----------------------------------"
if [ -L "$NGINX_SITE_LINK" ]; then
    rm -f "$NGINX_SITE_LINK"
    print_success "Nginx symlink removed"
fi

if [ -f "$NGINX_SITE_CONF" ]; then
    rm -f "$NGINX_SITE_CONF"
    print_success "Nginx configuration removed"
else
    print_warning "Nginx configuration not found"
fi

echo ""
echo "Step 6: Remove Project Directory"
echo "---------------------------------"
if [ -d "$PROJECT_DIR" ]; then
    rm -rf "$PROJECT_DIR"
    print_success "Project directory removed"
else
    print_warning "Project directory not found"
fi

echo ""
echo "Step 7: Restart Nginx"
echo "---------------------"
systemctl start nginx 2>/dev/null || true
if systemctl is-active --quiet nginx; then
    print_success "Nginx restarted"
else
    print_warning "Nginx failed to restart"
fi

echo ""
echo "=========================================="
print_success "Uninstallation Complete!"
echo "=========================================="
echo ""
echo "Backup location: $BACKUP_DIR"
echo ""
echo "Note: OpenVPN server itself was NOT affected by this uninstallation."
echo "If you want to remove OpenVPN, run:"
echo "  sudo systemctl disable openvpn@server"
echo "  sudo systemctl stop openvpn@server"
echo "  sudo apt remove openvpn  # Debian/Ubuntu"
echo ""
