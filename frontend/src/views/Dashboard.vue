<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card>
          <el-statistic title="总客户端数" :value="stats.total_clients">
            <template #suffix>个</template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <el-statistic title="活跃客户端" :value="stats.active_clients">
            <template #suffix>个</template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <el-statistic title="总服务器数" :value="stats.total_servers">
            <template #suffix>台</template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <el-statistic title="活跃服务器" :value="stats.active_servers">
            <template #suffix>台</template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top: 20px">
      <template #header>
        <span>OpenVPN 服务状态</span>
        <el-button
          v-if="!openvpnStatus.loading"
          type="primary"
          size="small"
          @click="refreshOpenVPNStatus"
        >
          <el-icon><Refresh /></el-icon>
        </el-button>
      </template>
      <div v-loading="openvpnStatus.loading">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="服务状态">
            <el-tag :type="openvpnStatus.data?.is_active ? 'success' : 'danger'">
              {{ openvpnStatus.data?.is_active ? '运行中' : '已停止' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="服务名称">
            {{ openvpnStatus.data?.service_name || '-' }}
          </el-descriptions-item>
        </el-descriptions>
        <div v-if="openvpnStatus.data?.is_active" style="margin-top: 20px">
          <el-button @click="restartService" :loading="actionLoading">
            <el-icon><VideoPlay /></el-icon>
            重启服务
          </el-button>
          <el-button @click="stopService" :loading="actionLoading">
            <el-icon><VideoPause /></el-icon>
            停止服务
          </el-button>
        </div>
        <div v-else style="margin-top: 20px">
          <el-button @click="startService" :loading="actionLoading">
            <el-icon><VideoPlay /></el-icon>
            启动服务
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <span>最近日志</span>
      </template>
      <el-table :data="stats.recent_logs" stripe>
        <el-table-column prop="username" label="用户" width="120" />
        <el-table-column prop="action" label="操作" />
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { dashboardAPI, openvpnAPI } from '@/api'
import { formatTime } from '@/utils/time'

const stats = ref({
  total_clients: 0,
  active_clients: 0,
  total_servers: 0,
  active_servers: 0,
  recent_logs: []
})

const openvpnStatus = ref({
  loading: false,
  data: null
})

const actionLoading = ref(false)

const loadStats = async () => {
  try {
    const res = await dashboardAPI.getStats()
    stats.value = res
  } catch (error) {
    ElMessage.error('加载统计数据失败')
  }
}

const refreshOpenVPNStatus = async () => {
  openvpnStatus.value.loading = true
  try {
    const res = await openvpnAPI.getStatus()
    openvpnStatus.value.data = res
  } catch (error) {
    ElMessage.error('获取服务状态失败')
  } finally {
    openvpnStatus.value.loading = false
  }
}

const startService = async () => {
  actionLoading.value = true
  try {
    await openvpnAPI.startService()
    ElMessage.success('服务启动成功')
    refreshOpenVPNStatus()
  } catch (error) {
    ElMessage.error('服务启动失败')
  } finally {
    actionLoading.value = false
  }
}

const stopService = async () => {
  actionLoading.value = true
  try {
    await openvpnAPI.stopService()
    ElMessage.success('服务停止成功')
    refreshOpenVPNStatus()
  } catch (error) {
    ElMessage.error('服务停止失败')
  } finally {
    actionLoading.value = false
  }
}

const restartService = async () => {
  actionLoading.value = true
  try {
    await openvpnAPI.restartService()
    ElMessage.success('服务重启成功')
    refreshOpenVPNStatus()
  } catch (error) {
    ElMessage.error('服务重启失败')
  } finally {
    actionLoading.value = false
  }
}

onMounted(() => {
  loadStats()
  refreshOpenVPNStatus()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}
</style>
