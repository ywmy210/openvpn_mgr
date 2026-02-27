#!/bin/bash
# Service script for OpenVPN Manager Backend

### BEGIN INIT INFO
# Provides:          openvpn-manager
# Required-Start:    $network $local_fs $remote_fs
# Required-Stop:     $network $local_fs $remote_fs
# Default-Start:     2 3 4 5
# Default-Stop:      0 1 6
# Short-Description:   OpenVPN Manager Flask Backend
# Description:       Flask application for managing OpenVPN servers and clients
### END INIT INFO

PROJECT_DIR="/home/ian/openvpn_mgr/backend"
VENV_DIR="$PROJECT_DIR/.venv"
APP_DIR="$PROJECT_DIR/app"
PID_FILE="/var/run/openvpn_manager.pid"
LOG_FILE="/var/log/openvpn_manager_backend.log"
USER="ian"

case "$1" in
    start)
        echo "Starting OpenVPN Manager Backend..."
        cd "$PROJECT_DIR"
        if [ -f "$PID_FILE" ]; then
            PID=$(cat "$PID_FILE")
            if ps -p $PID > /dev/null 2>&1; then
                echo "OpenVPN Manager is already running (PID: $PID)"
                exit 1
            else
                rm -f "$PID_FILE"
            fi
        fi
        
        sudo -u "$USER" $VENV_DIR/bin/python $APP_DIR/main.py > "$LOG_FILE" 2>&1 &
        echo $! | sudo tee "$PID_FILE" > /dev/null
        sleep 2
        
        if [ -f "$PID_FILE" ]; then
            echo "OpenVPN Manager Backend started successfully (PID: $(cat $PID_FILE))"
        else
            echo "Failed to start OpenVPN Manager Backend"
            exit 1
        fi
        ;;
    
    stop)
        echo "Stopping OpenVPN Manager Backend..."
        if [ -f "$PID_FILE" ]; then
            PID=$(cat "$PID_FILE")
            kill $PID 2>/dev/null
            rm -f "$PID_FILE"
            echo "OpenVPN Manager Backend stopped"
        else
            echo "OpenVPN Manager Backend is not running"
        fi
        ;;
    
    restart)
        $0 stop
        sleep 2
        $0 start
        ;;
    
    status)
        if [ -f "$PID_FILE" ]; then
            PID=$(cat "$PID_FILE")
            if ps -p $PID > /dev/null 2>&1; then
                echo "OpenVPN Manager Backend is running (PID: $PID)"
                exit 0
            else
                echo "OpenVPN Manager Backend is not running (stale PID file)"
                rm -f "$PID_FILE"
                exit 1
            fi
        else
            echo "OpenVPN Manager Backend is not running"
            exit 1
        fi
        ;;
    
    *)
        echo "Usage: $0 {start|stop|restart|status}"
        exit 1
        ;;
esac

exit 0
