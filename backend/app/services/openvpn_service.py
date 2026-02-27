"""OpenVPN service management functions."""
import subprocess
import os
from flask import current_app


def get_openvpn_status():
    """Get OpenVPN service status using systemd."""
    service_name = current_app.config['OPENVPN_SERVICE_NAME']
    
    try:
        result = subprocess.run(
            ['systemctl', 'is-active', service_name],
            capture_output=True,
            text=True
        )
        
        is_active = result.stdout.strip() == 'active'
        
        # Get detailed status
        status_result = subprocess.run(
            ['systemctl', 'status', service_name, '--no-pager'],
            capture_output=True,
            text=True
        )
        
        return {
            'is_active': is_active,
            'status': result.stdout.strip(),
            'service_name': service_name,
            'details': status_result.stdout[:1000]  # Limit output
        }
    except Exception as e:
        raise Exception(f"Failed to get OpenVPN status: {str(e)}")


def control_openvpn_service(action):
    """Control OpenVPN service (start, stop, restart)."""
    service_name = current_app.config['OPENVPN_SERVICE_NAME']
    
    if action not in ['start', 'stop', 'restart']:
        raise ValueError("Invalid action. Must be 'start', 'stop', or 'restart'")
    
    try:
        result = subprocess.run(
            ['systemctl', action, service_name],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            raise Exception(result.stderr)
        
        return {
            'success': True,
            'action': action,
            'message': f'Service {action}ed successfully'
        }
    except Exception as e:
        raise Exception(f"Failed to {action} service: {str(e)}")


def get_online_clients():
    """Get list of online clients from OpenVPN status file."""
    status_path = current_app.config['OPENVPN_STATUS_PATH']
    
    if not os.path.exists(status_path):
        raise FileNotFoundError(f"OpenVPN status file not found: {status_path}")
    
    clients = []
    
    try:
        with open(status_path, 'r') as f:
            lines = f.readlines()
        
        # Parse status file (format version 3)
        in_client_list = False
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('CLIENT_LIST'):
                in_client_list = True
                parts = line.split('\t')
                
                if len(parts) >= 5:
                    client = {
                        'name': parts[1],
                        'real_address': parts[2],
                        'virtual_address': parts[3],
                        'bytes_received': parts[4],
                        'bytes_sent': parts[5] if len(parts) > 5 else '0',
                        'connected_since': parts[6] if len(parts) > 6 else '',
                        'username': parts[7] if len(parts) > 7 else ''
                    }
                    clients.append(client)
            elif in_client_list and not line:
                break
    
    except Exception as e:
        raise Exception(f"Failed to parse status file: {str(e)}")
    
    return clients


def generate_client_certificate(client):
    """Generate a certificate for the client using Easy-RSA."""
    easyrsa_path = current_app.config['EASYRSA_PATH']
    client_name = client.name
    
    if not os.path.exists(easyrsa_path):
        raise FileNotFoundError(f"Easy-RSA path not found: {easyrsa_path}")
    
    try:
        # Change to Easy-RSA directory
        os.chdir(easyrsa_path)
        
        # Generate client certificate
        subprocess.run(
            ['./easyrsa', 'build-client-full', client_name, 'nopass'],
            check=True,
            capture_output=True
        )
        
        # Generate .ovpn file
        ovpn_content = _generate_ovpn_content(client_name)
        
        # Save .ovpn file
        export_path = current_app.config['OPENVPN_CLIENT_EXPORT_PATH']
        os.makedirs(export_path, exist_ok=True)
        
        ovpn_file = os.path.join(export_path, f'{client_name}.ovpn')
        with open(ovpn_file, 'w') as f:
            f.write(ovpn_content)
        
        return {
            'success': True,
            'message': 'Certificate generated successfully',
            'ovpn_content': ovpn_content,
            'ovpn_file': ovpn_file
        }
    except subprocess.CalledProcessError as e:
        raise Exception(f"Failed to generate certificate: {e.stderr.decode()}")
    except Exception as e:
        raise Exception(f"Certificate generation failed: {str(e)}")


def revoke_client_certificate(client):
    """Revoke a client certificate."""
    easyrsa_path = current_app.config['EASYRSA_PATH']
    client_name = client.name
    crl_path = current_app.config['OPENVPN_CRL_PATH']
    
    if not os.path.exists(easyrsa_path):
        raise FileNotFoundError(f"Easy-RSA path not found: {easyrsa_path}")
    
    try:
        # Change to Easy-RSA directory
        os.chdir(easyrsa_path)
        
        # Revoke certificate
        subprocess.run(
            ['./easyrsa', 'revoke', client_name],
            check=True,
            capture_output=True,
            input='yes\n'
        )
        
        # Generate new CRL
        subprocess.run(
            ['./easyrsa', 'gen-crl'],
            check=True,
            capture_output=True
        )
        
        # Copy CRL to OpenVPN directory
        if os.path.exists(crl_path):
            subprocess.run(
                ['cp', f'{easyrsa_path}/pki/crl.pem', crl_path],
                check=True
            )
        
        return {
            'success': True,
            'message': 'Certificate revoked successfully'
        }
    except subprocess.CalledProcessError as e:
        raise Exception(f"Failed to revoke certificate: {e.stderr.decode()}")
    except Exception as e:
        raise Exception(f"Certificate revocation failed: {str(e)}")


def disconnect_client(client_name):
    """Disconnect a client using OpenVPN management interface."""
    host = current_app.config['OPENVPN_MANAGEMENT_HOST']
    port = current_app.config['OPENVPN_MANAGEMENT_PORT']
    
    try:
        import socket
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((host, port))
        
        # Send kill command
        command = f'kill {client_name}\n'
        sock.sendall(command.encode())
        
        # Read response
        response = sock.recv(1024).decode()
        
        sock.close()
        
        if 'ERROR' in response:
            raise Exception(f"Management interface error: {response}")
        
        return {
            'success': True,
            'message': f'Client {client_name} disconnected successfully'
        }
    except Exception as e:
        raise Exception(f"Failed to disconnect client: {str(e)}")


def write_ccd(client_name, fixed_ip=None):
    """Write client configuration directory (CCD) file."""
    ccd_path = current_app.config['CCD_PATH']
    os.makedirs(ccd_path, exist_ok=True)
    
    ccd_file = os.path.join(ccd_path, client_name)
    
    try:
        with open(ccd_file, 'w') as f:
            if fixed_ip:
                f.write(f'ifconfig-push {fixed_ip}\n')
        
        return {
            'success': True,
            'message': 'CCD updated successfully'
        }
    except Exception as e:
        raise Exception(f"Failed to write CCD: {str(e)}")


def _generate_ovpn_content(client_name):
    """Generate .ovpn configuration file content."""
    easyrsa_path = current_app.config['EASYRSA_PATH']
    ta_key_path = current_app.config['TA_KEY_PATH']
    openvpn_base_path = current_app.config['OPENVPN_BASE_PATH']
    
    # Read certificate files
    ca_path = os.path.join(easyrsa_path, 'pki/ca.crt')
    cert_path = os.path.join(easyrsa_path, f'pki/issued/{client_name}.crt')
    key_path = os.path.join(easyrsa_path, f'pki/private/{client_name}.key')
    
    with open(ca_path, 'r') as f:
        ca_content = f.read()
    
    with open(cert_path, 'r') as f:
        cert_content = f.read()
    
    with open(key_path, 'r') as f:
        key_content = f.read()
    
    ta_content = ""
    if os.path.exists(ta_key_path):
        with open(ta_key_path, 'r') as f:
            ta_content = f.read()
    
    # Generate configuration
    ovpn_config = f"""client
dev tun
proto tcp
remote YOUR_SERVER_IP 1194
resolv-retry infinite
nobind
persist-key
persist-tun
remote-cert-tls server
cipher AES-256-GCM
auth SHA256
verb 3

<ca>
{ca_content}
</ca>

<cert>
{cert_content}
</cert>

<key>
{key_content}
</key>
"""
    
    if ta_content:
        ovpn_config += f"""
<tls-auth>
{ta_content}
</tls-auth>
key-direction 1
"""
    
    return ovpn_config
