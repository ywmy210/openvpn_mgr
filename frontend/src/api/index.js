import http from './http'

export const authAPI = {
  login: (data) => http.post('/auth/login', data)
}

export const clientAPI = {
  getClients: (params) => http.get('/clients', { params }),
  getClient: (id) => http.get(`/clients/${id}`),
  createClient: (data) => http.post('/clients', data),
  updateClient: (id, data) => http.patch(`/clients/${id}`, data),
  deleteClient: (id) => http.delete(`/clients/${id}`),
  generateCert: (id) => http.post(`/clients/${id}/cert`),
  revokeCert: (id) => http.post(`/clients/${id}/revoke`),
  getOnlineClients: () => http.get('/clients/online'),
  disconnectClient: (id) => http.post(`/clients/${id}/disconnect`),
  updateCCD: (id, data) => http.patch(`/clients/${id}/ccd`, data)
}

export const serverAPI = {
  getServers: () => http.get('/servers'),
  getServer: (id) => http.get(`/servers/${id}`),
  createServer: (data) => http.post('/servers', data),
  updateServer: (id, data) => http.patch(`/servers/${id}`, data),
  deleteServer: (id) => http.delete(`/servers/${id}`)
}

export const logAPI = {
  getAuditLogs: (params) => http.get('/logs/audit', { params })
}

export const openvpnAPI = {
  getStatus: () => http.get('/openvpn/status'),
  startService: () => http.post('/openvpn/start'),
  stopService: () => http.post('/openvpn/stop'),
  restartService: () => http.post('/openvpn/restart')
}

export const dashboardAPI = {
  getStats: () => http.get('/dashboard/stats')
}

export const userAPI = {
  getUsers: () => http.get('/users'),
  createUser: (data) => http.post('/users', data),
  updateUser: (id, data) => http.patch(`/users/${id}`, data),
  deleteUser: (id) => http.delete(`/users/${id}`)
}
