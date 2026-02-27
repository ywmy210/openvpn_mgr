<template>
  <div class="logs">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>审计日志</span>
        </div>
      </template>

      <!-- 筛选表单 -->
      <el-form :model="filterForm" inline style="margin-bottom: 20px">
        <el-form-item label="操作类型">
          <el-select v-model="filterForm.action" placeholder="全部" clearable @change="loadLogs">
            <el-option label="登录" value="login" />
            <el-option label="创建" value="create" />
            <el-option label="更新" value="update" />
            <el-option label="删除" value="delete" />
            <el-option label="生成证书" value="generate_cert" />
            <el-option label="吊销证书" value="revoke_cert" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始时间">
          <el-date-picker
            v-model="filterForm.start_date"
            type="datetime"
            placeholder="选择开始时间"
            @change="loadLogs"
          />
        </el-form-item>
        <el-form-item label="结束时间">
          <el-date-picker
            v-model="filterForm.end_date"
            type="datetime"
            placeholder="选择结束时间"
            @change="loadLogs"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadLogs">查询</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 日志列表 -->
      <el-table :data="logs" v-loading="loading" stripe>
        <el-table-column prop="username" label="用户" width="120" />
        <el-table-column prop="action" label="操作" width="150" />
        <el-table-column prop="target_type" label="目标类型" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ row.target_type || '-' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="client_name" label="客户端" width="150">
          <template #default="{ row }">
            {{ row.client_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="details" label="详情" show-overflow-tooltip />
        <el-table-column prop="ip_address" label="IP地址" width="150" />
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadLogs"
        @current-change="loadLogs"
        style="margin-top: 20px; justify-content: center"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { logAPI } from '@/api'
import { formatTime } from '@/utils/time'

const loading = ref(false)
const logs = ref([])

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const filterForm = reactive({
  action: '',
  start_date: null,
  end_date: null
})

const loadLogs = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.pageSize
    }

    if (filterForm.action) params.action = filterForm.action
    if (filterForm.start_date) params.start_date = new Date(filterForm.start_date).toISOString()
    if (filterForm.end_date) params.end_date = new Date(filterForm.end_date).toISOString()

    const res = await logAPI.getAuditLogs(params)
    logs.value = res.items
    pagination.total = res.total
  } catch (error) {
    ElMessage.error('加载日志失败')
  } finally {
    loading.value = false
  }
}

const resetFilter = () => {
  filterForm.action = ''
  filterForm.start_date = null
  filterForm.end_date = null
  pagination.page = 1
  loadLogs()
}

onMounted(() => {
  loadLogs()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
