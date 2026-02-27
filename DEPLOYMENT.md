# OpenVPN Manager 部署文档

本文档详细说明 OpenVPN Manager 的生产环境部署流程。

## 目录

- [环境要求](#环境要求)
- [目录结构](#目录结构)
- [快速部署](#快速部署)
- [手动部署](#手动部署)
- [配置说明](#配置说明)
- [服务管理](#服务管理)
- [升级更新](#升级更新)
- [故障排查](#故障排查)

---

## 环境要求

### 系统要求

| 项目 | 要求 |
|------|------|
| 操作系统 | Debian 11+ / Ubuntu 20.04+ / CentOS 8+ |
| Python | 3.10+ |
| Node.js | 18+ |
| Nginx | 1.18+ |

### 软件依赖

- OpenVPN Server（systemd 管理）
- Easy-RSA（证书管理）
- SQLite3

### 权限要求

- 部署用户需要 sudo 权限
- 后端服务需要 root 权限（用于管理 OpenVPN systemd 服务）

---

## 目录结构

```
/opt/openvpn_mgr/
├── backend/
│   ├── .env                    # 后端环境变量
│   ├── .venv/                  # Python 虚拟环境
│   ├── app/                    # Flask 应用
│   ├── requirements.txt        # Python 依赖
│   └── openvpn_manager.db      # SQLite 数据库
├── frontend/
│   ├── .env                    # 前端环境变量
│   ├── ovpnmanager/            # 构建产物（Nginx 读取）
│   ├── src/                    # Vue 源码
│   └── package.json
└── docs/
    ├── nginx.conf              # Nginx 配置
    ├── server.conf             # OpenVPN 配置示例
    └── openvpn-manager.service # Systemd 服务文件
```

---

## 快速部署

### 1. 克隆项目到部署目录

```bash
sudo mkdir -p /opt
sudo chown $USER:$USER /opt
git clone <repository-url> /opt/openvpn_mgr
cd /opt/openvpn_mgr
```

### 2. 配置环境变量

**后端配置** `backend/.env`：

```bash
# 修改以下关键配置
SECRET_KEY=<生成一个随机密钥>
JWT_SECRET_KEY=<生成一个随机密钥>
DEFAULT_ADMIN_USERNAME=<你的管理员用户名>
DEFAULT_ADMIN_PASSWORD=<你的管理员密码>
```

生成密钥示例：
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

**前端配置** `frontend/.env`：

```bash
# 生产环境
VITE_API_BASE=/api
```

### 3. 执行部署脚本

```bash
chmod +x deploy.sh
./deploy.sh
```

### 4. 验证部署

```bash
# 检查服务状态
sudo systemctl status openvpn-manager
sudo systemctl status nginx

# 测试 API
curl http://localhost/api/health
```

访问 `http://<server-ip>/ovpnmanager/` 进入管理界面。

---

## 手动部署

如果需要更精细的控制，可以按以下步骤手动部署。

### 1. 安装系统依赖

**Debian/Ubuntu：**
```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nodejs npm nginx
```

**CentOS/RHEL：**
```bash
sudo dnf install -y python39 python39-pip nodejs npm nginx
```

### 2. 部署后端

```bash
cd /opt/openvpn_mgr/backend

# 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
vim .env
```

### 3. 构建前端

```bash
cd /opt/openvpn_mgr/frontend

# 安装依赖
npm install

# 生产环境构建
npm run build
```

### 4. 配置 Nginx

```bash
# 复制配置文件
sudo cp /opt/openvpn_mgr/docs/nginx.conf /etc/nginx/sites-available/openvpn_manager
sudo ln -s /etc/nginx/sites-available/openvpn_manager /etc/nginx/sites-enabled/

# 测试并重载
sudo nginx -t
sudo systemctl reload nginx
```

### 5. 配置 Systemd 服务

```bash
# 复制服务文件
sudo cp /opt/openvpn_mgr/docs/openvpn-manager.service /etc/systemd/system/

# 重载并启用
sudo systemctl daemon-reload
sudo systemctl enable openvpn-manager
sudo systemctl start openvpn-manager
```

---

## 配置说明

### 后端环境变量 (`backend/.env`)

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DEPLOY_BASE_PATH` | 部署基础路径 | `/opt/openvpn_mgr` |
| `SECRET_KEY` | Flask 签名密钥 | - |
| `JWT_SECRET_KEY` | JWT 签名密钥 | - |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token 过期时间（分钟） | `60` |
| `DATABASE_URL` | 数据库连接字符串 | `sqlite:///openvpn_manager.db` |
| `OPENVPN_SERVICE_NAME` | OpenVPN systemd 服务名 | `openvpn@server` |
| `OPENVPN_BASE_PATH` | OpenVPN 配置目录 | `/etc/openvpn` |
| `EASYRSA_PATH` | Easy-RSA 目录 | `/etc/openvpn/easy-rsa` |
| `CCD_PATH` | 客户端配置目录 | `/etc/openvpn/ccd` |
| `OPENVPN_STATUS_PATH` | 状态文件路径 | `/var/log/openvpn/openvpn-status.log` |
| `OPENVPN_MANAGEMENT_HOST` | 管理接口主机 | `127.0.0.1` |
| `OPENVPN_MANAGEMENT_PORT` | 管理接口端口 | `7505` |
| `OPENVPN_CRL_PATH` | CRL 文件路径 | `/etc/openvpn/crl.pem` |
| `OPENVPN_CLIENT_EXPORT_PATH` | 客户端导出目录 | `/tmp/openvpn_clients` |
| `TA_KEY_PATH` | TLS Auth 密钥路径 | `/etc/openvpn/ta.key` |
| `SERVER_CONF_PATH` | 服务器配置文件路径 | `/etc/openvpn/server.conf` |
| `DEFAULT_ADMIN_USERNAME` | 默认管理员用户名 | `admin` |
| `DEFAULT_ADMIN_PASSWORD` | 默认管理员密码 | `admin456` |

### 前端环境变量 (`frontend/.env`)

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `VITE_API_BASE` | 后端 API 地址 | `http://localhost:8000/api` |

**生产环境配置：**
```bash
VITE_API_BASE=/api
```

### Nginx 配置 (`docs/nginx.conf`)

```nginx
server {
    listen 80;
    server_name localhost;

    # 前端
    location /ovpnmanager/ {
        root /opt/openvpn_mgr/frontend;
        try_files $uri $uri/ /ovpnmanager/index.html;
        index index.html;
    }

    # 后端 API
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 健康检查
    location /health {
        proxy_pass http://127.0.0.1:8000/api/health;
    }
}
```

### OpenVPN 配置要求

确保 `server.conf` 包含以下配置：

```conf
# 管理接口（必须）
management 127.0.0.1 7505

# 状态文件（必须）
status /var/log/openvpn/openvpn-status.log
status-version 3

# CRL 验证（推荐）
crl-verify /etc/openvpn/crl.pem

# 客户端配置目录
client-config-dir /etc/openvpn/ccd
```

---

## 服务管理

### Systemd 服务

| 操作 | 命令 |
|------|------|
| 启动后端 | `sudo systemctl start openvpn-manager` |
| 停止后端 | `sudo systemctl stop openvpn-manager` |
| 重启后端 | `sudo systemctl restart openvpn-manager` |
| 查看状态 | `sudo systemctl status openvpn-manager` |
| 查看日志 | `sudo journalctl -u openvpn-manager -f` |
| 开机自启 | `sudo systemctl enable openvpn-manager` |
| 禁用自启 | `sudo systemctl disable openvpn-manager` |

### Nginx 服务

| 操作 | 命令 |
|------|------|
| 启动 | `sudo systemctl start nginx` |
| 停止 | `sudo systemctl stop nginx` |
| 重启 | `sudo systemctl restart nginx` |
| 重载配置 | `sudo systemctl reload nginx` |
| 测试配置 | `sudo nginx -t` |

### 日志位置

| 日志 | 路径 |
|------|------|
| 后端服务日志 | `sudo journalctl -u openvpn-manager` |
| Nginx 访问日志 | `/var/log/nginx/access.log` |
| Nginx 错误日志 | `/var/log/nginx/error.log` |
| OpenVPN 日志 | `/var/log/openvpn/openvpn.log` |

---

## 升级更新

### 1. 备份数据

```bash
# 备份数据库
cp /opt/openvpn_mgr/backend/openvpn_manager.db /opt/openvpn_manager.db.bak

# 备份环境变量
cp /opt/openvpn_mgr/backend/.env /opt/.env.bak
```

### 2. 拉取更新

```bash
cd /opt/openvpn_mgr
git pull
```

### 3. 更新后端

```bash
cd /opt/openvpn_mgr/backend
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. 更新前端

```bash
cd /opt/openvpn_mgr/frontend
npm install
npm run build
```

### 5. 重启服务

```bash
sudo systemctl restart openvpn-manager
sudo systemctl reload nginx
```

---

## 故障排查

### 后端服务无法启动

```bash
# 查看详细日志
sudo journalctl -u openvpn-manager -n 100 --no-pager

# 检查配置文件
cat /opt/openvpn_mgr/backend/.env

# 手动启动测试
cd /opt/openvpn_mgr/backend
source .venv/bin/activate
python app/main.py
```

### Nginx 502 错误

1. 检查后端服务是否运行：
   ```bash
   sudo systemctl status openvpn-manager
   ```

2. 检查端口是否监听：
   ```bash
   ss -tlnp | grep 8000
   ```

3. 检查 SELinux（CentOS/RHEL）：
   ```bash
   sudo setsebool -P httpd_can_network_connect 1
   ```

### 前端页面空白

1. 检查构建产物：
   ```bash
   ls -la /opt/openvpn_mgr/frontend/ovpnmanager/
   ```

2. 检查 Nginx 配置：
   ```bash
   sudo nginx -t
   ```

3. 检查浏览器控制台错误

### 无法连接 OpenVPN 管理接口

1. 确认 OpenVPN 配置：
   ```bash
   grep management /etc/openvpn/server.conf
   ```

2. 测试连接：
   ```bash
   telnet 127.0.0.1 7505
   ```

### 证书操作失败

1. 检查 Easy-RSA 路径：
   ```bash
   ls -la /etc/openvpn/easy-rsa/
   ```

2. 检查权限：
   ```bash
   ls -la /etc/openvpn/easy-rsa/pki/
   ```

---

## 安全建议

1. **修改默认密码**：首次登录后立即修改管理员密码
2. **使用 HTTPS**：配置 SSL 证书，启用 HTTPS
3. **限制访问**：配置防火墙规则，限制管理界面访问来源
4. **定期备份**：定期备份数据库和证书
5. **更新密钥**：生产环境务必更换 `SECRET_KEY` 和 `JWT_SECRET_KEY`

---

## 联系支持

如有问题，请提交 Issue 或查阅项目文档。
