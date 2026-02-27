<template>
  <div class="clients">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>客户端管理</span>
          <div>
            <el-button @click="loadOnlineClients" :loading="loadingOnline">
              <el-icon><Refresh /></el-icon>
              在线客户端
            </el-button>
            <el-button type="primary" @click="showCreateDialog">
              <el-icon><Plus /></el-icon>
              添加客户端
            </el-button>
          </div>
        </div>
      </template>

      <!-- 在线客户端列表 -->
      <div v-if="onlineClients.length > 0" style="margin-bottom: 20px; padding: 15px; background: #f0f9ff; border-radius: 4px;">
        <h4 style="margin-bottom: 10px;">在线客户端 ({{ onlineClients.length }})</h4>
        <el-table :data="onlineClients" size="small">
          <el-table-column prop="name" label="客户端" width="150" />
          <el-table-column prop="real_address" label="真实地址" />
          <el-table-column prop="virtual_address" label="虚拟地址" width="150" />
          <el-table-column prop="connected_since" label="连接时间" width="180">
            <template #default="{ row }">
              {{ formatTime(row.connected_since, 'YYYY-MM-DD HH:mm:ss') }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button type="danger" size="small" @click="handleDisconnect(row.name)">
                断开
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 客户端列表 -->
      <el-table :data="clients" v-loading="loading" stripe>
        <el-table-column prop="name" label="名称" width="150" />
        <el-table-column prop="email" label="邮箱" width="200" />
        <el-table-column prop="server_name" label="服务器" width="150" />
        <el-table-column label="证书状态" width="120">
          <template #default="{ row }">
            <el-tag :type="row.has_certificate ? 'success' : 'info'">
              {{ row.has_certificate ? '已生成' : '未生成' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="fixed_ip" label="固定IP" width="150" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="300" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="showEditDialog(row)">编辑</el-button>
            <el-button size="small" type="primary" @click="showCCDDialog(row)">CCD</el-button>
            <el-dropdown @command="(cmd) => handleCommand(cmd, row)">
              <el-button size="small">
                证书 <el-icon><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="generate" :disabled="row.has_certificate">
                    生成证书
                  </el-dropdown-item>
                  <el-dropdown-item command="download" :disabled="!row.has_certificate">
                    下载证书
                  </el-dropdown-item>
                  <el-dropdown-item command="revoke" :disabled="!row.has_certificate">
                    吊销证书
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadClients"
        @current-change="loadClients"
        style="margin-top: 20px; justify-content: center"
      />
    </el-card>

    <!-- 创建/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" :disabled="!!form.id" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-form-item label="服务器" prop="server_id" v-if="!form.id">
          <el-select v-model="form.server_id" placeholder="请选择服务器" style="width: 100%">
            <el-option
              v-for="server in servers"
              :key="server.id"
              :label="server.name"
              :value="server.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-switch v-model="form.is_active" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <!-- CCD 配置对话框 -->
    <el-dialog v-model="ccdDialogVisible" title="CCD 配置" width="400px">
      <el-form :model="ccdForm" label-width="80px">
        <el-form-item label="固定IP">
          <el-input v-model="ccdForm.fixed_ip" placeholder="例如: 10.8.0.100 255.255.255.0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="ccdDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCCDSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { clientAPI, serverAPI } from '@/api'
import { formatTime } from '@/utils/time'

const loading = ref(false)
const loadingOnline = ref(false)
const clients = ref([])
const onlineClients = ref([])
const servers = ref([])
const submitting = ref(false)

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const dialogVisible = ref(false)
const dialogTitle = ref('添加客户端')
const formRef = ref()
const form = reactive({
  id: null,
  name: '',
  email: '',
  server_id: null,
  is_active: true,
  description: ''
})

const ccdDialogVisible = ref(false)
const ccdForm = reactive({
  id: null,
  name: '',
  fixed_ip: ''
})

const rules = {
  name: [{ required: true, message: '请输入客户端名称', trigger: 'blur' }],
  server_id: [{ required: true, message: '请选择服务器', trigger: 'change' }]
}

const loadClients = async () => {
  loading.value = true
  try {
    const res = await clientAPI.getClients({
      page: pagination.page,
      per_page: pagination.pageSize
    })
    clients.value = res.items
    pagination.total = res.total
  } catch (error) {
    ElMessage.error('加载客户端列表失败')
  } finally {
    loading.value = false
  }
}

const loadOnlineClients = async () => {
  loadingOnline.value = true
  try {
    const res = await clientAPI.getOnlineClients()
    onlineClients.value = res.items
  } catch (error) {
    ElMessage.error('加载在线客户端失败')
  } finally {
    loadingOnline.value = false
  }
}

const loadServers = async () => {
  try {
    const res = await serverAPI.getServers()
    servers.value = res
  } catch (error) {
    ElMessage.error('加载服务器列表失败')
  }
}

const showCreateDialog = () => {
  dialogTitle.value = '添加客户端'
  Object.assign(form, {
    id: null,
    name: '',
    email: '',
    server_id: null,
    is_active: true,
    description: ''
  })
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  dialogTitle.value = '编辑客户端'
  Object.assign(form, row)
  dialogVisible.value = true
}

const showCCDDialog = (row) => {
  Object.assign(ccdForm, {
    id: row.id,
    name: row.name,
    fixed_ip: row.fixed_ip || ''
  })
  ccdDialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate()
  if (!valid) return

  submitting.value = true
  try {
    if (form.id) {
      await clientAPI.updateClient(form.id, {
        email: form.email,
        is_active: form.is_active,
        description: form.description
      })
      ElMessage.success('更新成功')
    } else {
      await clientAPI.createClient({
        name: form.name,
        email: form.email,
        server_id: form.server_id,
        is_active: form.is_active,
        description: form.description
      })
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadClients()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '操作失败')
  } finally {
    submitting.value = false
  }
}

const handleCCDSubmit = async () => {
  submitting.value = true
  try {
    await clientAPI.updateCCD(ccdForm.id, {
      fixed_ip: ccdForm.fixed_ip
    })
    ElMessage.success('CCD 配置成功')
    ccdDialogVisible.value = false
    loadClients()
  } catch (error) {
    ElMessage.error('CCD 配置失败')
  } finally {
    submitting.value = false
  }
}

const handleCommand = async (command, row) => {
  if (command === 'generate') {
    await ElMessageBox.confirm('确认生成客户端证书？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    try {
      const res = await clientAPI.generateCert(row.id)
      ElMessage.success('证书生成成功')
      loadClients()

      // Auto download
      const blob = new Blob([res.ovpn_content], { type: 'text/plain' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${row.name}.ovpn`
      a.click()
      URL.revokeObjectURL(url)
    } catch (error) {
      ElMessage.error('证书生成失败')
    }
  } else if (command === 'download') {
    try {
      const res = await clientAPI.generateCert(row.id)
      const blob = new Blob([res.ovpn_content], { type: 'text/plain' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${row.name}.ovpn`
      a.click()
      URL.revokeObjectURL(url)
    } catch (error) {
      ElMessage.error('下载失败')
    }
  } else if (command === 'revoke') {
    await ElMessageBox.confirm('确认吊销客户端证书？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    try {
      await clientAPI.revokeCert(row.id)
      ElMessage.success('证书吊销成功')
      loadClients()
    } catch (error) {
      ElMessage.error('证书吊销失败')
    }
  }
}

const handleDisconnect = async (clientName) => {
  await ElMessageBox.confirm(`确认断开客户端 ${clientName}？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    const client = clients.value.find(c => c.name === clientName)
    if (client) {
      await clientAPI.disconnectClient(client.id)
      ElMessage.success('断开成功')
      loadOnlineClients()
    }
  } catch (error) {
    ElMessage.error('断开失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确认删除该客户端？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await clientAPI.deleteClient(row.id)
    ElMessage.success('删除成功')
    loadClients()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(() => {
  loadClients()
  loadServers()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
