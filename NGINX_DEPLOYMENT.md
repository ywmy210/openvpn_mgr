# OpenVPN Manager Nginx Deployment Guide

## Prerequisites

- Ubuntu/Debian system with sudo access
- Python 3.10+
- Node.js 18+
- Nginx installed

## Quick Deploy

### Option 1: Using the Automated Deploy Script

The easiest way to deploy is using the provided deployment script:

```bash
cd /home/ian/openvpn_mgr
./deploy.sh
```

This script will:
1. Build the Vue 3 frontend
2. Deploy frontend to Nginx webroot
3. Setup Python virtual environment (if needed)
4. Configure Nginx reverse proxy
5. Start both backend and Nginx services

### Option 2: Manual Deployment

#### Step 1: Build Frontend

```bash
cd /home/ian/openvpn_mgr/frontend
npm install
npm run build
```

#### Step 2: Deploy Frontend

```bash
sudo mkdir -p /var/www/wwwroot
sudo cp -r ovpnmanager /var/www/wwwroot/
sudo chown -R www-data:www-data /var/www/wwwroot/ovpnmanager
sudo chmod -R 755 /var/www/wwwroot/ovpnmanager
```

#### Step 3: Setup Backend

```bash
cd /home/ian/openvpn_mgr/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

#### Step 4: Configure Nginx

```bash
sudo cp /home/ian/openvpn_mgr/docs/nginx.conf /etc/nginx/sites-available/openvpn_manager
sudo ln -s /etc/nginx/sites-available/openvpn_manager /etc/nginx/sites-enabled/
sudo nginx -t
```

#### Step 5: Start Backend

Using the service script:
```bash
./openvpn-manager-service.sh start
```

Or using systemd (recommended):
```bash
sudo cp openvpn-manager.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable openvpn-manager
sudo systemctl start openvpn-manager
```

Or manually:
```bash
cd /home/ian/openvpn_mgr/backend
.venv/bin/python app/main.py
```

#### Step 6: Start Nginx

```bash
sudo systemctl restart nginx
sudo systemctl enable nginx
```

## Access the Application

- **Frontend**: http://localhost/ovpnmanager/
- **Backend API**: http://localhost/api
- **Health Check**: http://localhost/health

**Default Credentials:**
- Username: `admin`
- Password: `admin456`

## Service Management

### Backend Service

Using init script:
```bash
./openvpn-manager-service.sh start    # Start service
./openvpn-manager-service.sh stop     # Stop service
./openvpn-manager-service.sh restart  # Restart service
./openvpn-manager-service.sh status   # Check status
```

Using systemd:
```bash
sudo systemctl start openvpn-manager
sudo systemctl stop openvpn-manager
sudo systemctl restart openvpn-manager
sudo systemctl status openvpn-manager
```

### Nginx Service

```bash
sudo systemctl start nginx
sudo systemctl stop nginx
sudo systemctl restart nginx
sudo systemctl status nginx
sudo nginx -t              # Test configuration
```

## Logs

- **Backend log**: `/var/log/openvpn_manager_backend.log`
- **Nginx access log**: `/var/log/nginx/access.log`
- **Nginx error log**: `/var/log/nginx/error.log`

## Nginx Configuration Details

The Nginx configuration includes:

1. **Frontend Serving**: Serves the Vue 3 SPA at `/ovpnmanager/`
2. **API Proxy**: Proxies `/api` requests to Flask backend on port 8000
3. **Health Check**: Provides `/health` endpoint for monitoring
4. **Static Asset Caching**: Caches JS/CSS files for 1 year
5. **Security**: Denies access to hidden files
6. **Proxy Headers**: Sets proper headers for request forwarding

## Customization

### Change Domain Name

Edit `/etc/nginx/sites-available/openvpn_manager`:

```nginx
server_name your-domain.com;
```

### Change Backend Port

If Flask backend runs on a different port, update the proxy_pass:

```nginx
location /api {
    proxy_pass http://127.0.0.1:YOUR_PORT;
}
```

### SSL/TLS Configuration

For HTTPS support, obtain SSL certificates and modify Nginx config:

```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    # ... rest of the configuration
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}
```

## Troubleshooting

### Backend Won't Start

Check the log:
```bash
tail -f /var/log/openvpn_manager_backend.log
```

Common issues:
- Port 8000 already in use: `sudo lsof -i :8000`
- Python dependencies missing: `cd backend && .venv/bin/pip install -r requirements.txt`

### Nginx 404 Errors

Check Nginx configuration:
```bash
sudo nginx -t
```

Verify frontend files:
```bash
ls -la /var/www/wwwroot/ovpnmanager/
```

### API Connection Refused

Ensure Flask backend is running:
```bash
./openvpn-manager-service.sh status
```

Check if port 8000 is listening:
```bash
sudo netstat -tuln | grep 8000
```

### Permissions Issues

Fix file permissions:
```bash
sudo chown -R www-data:www-data /var/www/wwwroot/ovpnmanager
sudo chmod -R 755 /var/www/wwwroot/ovpnmanager
```

## Production Recommendations

1. **Use Gunicorn** for production WSGI server instead of Flask dev server:

```bash
pip install gunicorn
gunicorn -w 4 -b 127.0.0.1:8000 app.main:app
```

2. **Update SECRET_KEY** in `backend/.env` with a strong random key:

```bash
python3 -c 'import secrets; print(secrets.token_hex(32))'
```

3. **Change default admin password** in `backend/.env`

4. **Configure firewall** to allow only necessary ports:
```bash
sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH
sudo ufw enable
```

5. **Set up log rotation** for backend logs:
```bash
sudo nano /etc/logrotate.d/openvpn-manager
```

Contents:
```
/var/log/openvpn_manager_backend.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 0640 ian ian
}
```

## Monitoring

### Check Backend Status

```bash
curl http://localhost/health
```

### Check Nginx Status

```bash
sudo systemctl status nginx
```

### View Real-time Logs

Backend:
```bash
tail -f /var/log/openvpn_manager_backend.log
```

Nginx:
```bash
tail -f /var/log/nginx/error.log
```

## Backup

### Database Backup

```bash
cp /home/ian/openvpn_mgr/backend/instance/openvpn_manager.db /backup/openvpn_manager_$(date +%Y%m%d).db
```

### Configuration Backup

```bash
tar -czf backup/openvpn_manager_config_$(date +%Y%m%d).tar.gz \
    /home/ian/openvpn_mgr/backend/.env \
    /etc/nginx/sites-available/openvpn_manager
```

## Uninstall

```bash
# Stop services
sudo systemctl stop nginx
sudo systemctl stop openvpn-manager
sudo systemctl disable openvpn-manager
sudo systemctl disable nginx

# Remove systemd service
sudo rm /etc/systemd/system/openvpn-manager.service
sudo systemctl daemon-reload

# Remove Nginx config
sudo rm /etc/nginx/sites-enabled/openvpn_manager
sudo rm /etc/nginx/sites-available/openvpn_manager

# Remove files
sudo rm -rf /var/www/wwwroot/ovpnmanager
```

## Support

For issues or questions:
- Check logs: `/var/log/openvpn_manager_backend.log` and `/var/log/nginx/error.log`
- Review documentation in `docs/` directory
- Check Nginx configuration: `sudo nginx -t`
