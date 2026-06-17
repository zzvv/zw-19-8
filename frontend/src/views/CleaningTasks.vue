<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openCreateDialog()" v-if="!isHousekeeper">
        <el-icon><Plus /></el-icon> 新增任务
      </el-button>
      <el-button type="success" @click="handleBatchAutoAssign" v-if="!isHousekeeper">
        <el-icon><MagicStick /></el-icon> 批量自动分派
      </el-button>
      <el-button @click="loadWorkload" v-if="!isHousekeeper">
        <el-icon><DataAnalysis /></el-icon> 查看工作量
      </el-button>
      <el-button @click="load">
        <el-icon><Refresh /></el-icon> 刷新
      </el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="待分派" value="pending" />
        <el-option label="已分派" value="assigned" />
        <el-option label="进行中" value="in_progress" />
        <el-option label="待验收" value="for_check" />
        <el-option label="已完成" value="completed" />
        <el-option label="已打回" value="rejected" />
      </el-select>
      <el-select v-model="filterDirtLevel" placeholder="脏污等级" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="轻微" value="light" />
        <el-option label="一般" value="medium" />
        <el-option label="严重" value="heavy" />
      </el-select>
      <el-switch v-model="onlyOverdue" active-text="仅显示超时" style="margin-left: 12px;" />
    </div>

    <el-table :data="filteredList" size="small" border v-loading="loading">
      <el-table-column prop="task_no" label="任务编号" width="160" />
      <el-table-column prop="room.room_no" label="房间号" width="100" />
      <el-table-column prop="room.room_type.name" label="房型" width="120" />
      <el-table-column prop="dirt_level" label="脏污等级" width="100">
        <template #default="{ row }">
          <el-tag :type="dirtLevelType(row.dirt_level)" size="small">{{ dirtLevelText(row.dirt_level) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="priority" label="优先级" width="80">
        <template #default="{ row }">
          <el-tag :type="priorityType(row.priority)" size="small">{{ row.priority }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <div class="status-cell">
            <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
            <el-tag v-if="row.is_overdue" type="danger" size="small" effect="dark" style="margin-left: 4px;">超时</el-tag>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="housekeeper.real_name" label="保洁员" width="100">
        <template #default="{ row }">
          {{ row.housekeeper?.real_name || row.housekeeper?.username || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="estimated_minutes" label="预计时长" width="90">
        <template #default="{ row }">{{ row.estimated_minutes }}分钟</template>
      </el-table-column>
      <el-table-column prop="deadline" label="截止时间" width="170">
        <template #default="{ row }">
          <span :class="{ 'overdue-text': row.is_overdue }">
            {{ row.deadline ? formatDateTime(row.deadline) : '-' }}
          </span>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="170">
        <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
      <el-table-column label="操作" width="300" fixed="right">
        <template #default="{ row }">
          <template v-if="row.status === 'pending' && !isHousekeeper">
            <el-button size="small" text type="primary" @click="openAssignDialog(row)">分派</el-button>
            <el-button size="small" text type="success" @click="handleAutoAssign(row)">自动分派</el-button>
          </template>
          <template v-if="(row.status === 'assigned' || row.status === 'rejected') && canOperateTask(row)">
            <el-button size="small" text type="primary" @click="handleStart(row)">开始</el-button>
          </template>
          <template v-if="row.status === 'in_progress' && canOperateTask(row)">
            <el-button size="small" text type="success" @click="openCompleteDialog(row)">完成</el-button>
          </template>
          <template v-if="row.status === 'for_check' && !isHousekeeper">
            <el-button size="small" text type="success" @click="openAcceptDialog(row)">验收</el-button>
          </template>
          <template v-if="row.status !== 'completed' && row.status !== 'pending' && !isHousekeeper">
            <el-button size="small" text type="warning" @click="openReassignDialog(row)">改派</el-button>
          </template>
          <el-button size="small" text type="danger" @click="handleDelete(row)" v-if="!isHousekeeper">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="createDialogVisible" title="新增保洁任务" width="520px">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="房间">
          <el-select v-model="createForm.room_id" style="width: 100%" filterable>
            <el-option v-for="r in rooms" :key="r.id" :label="r.room_no + ' - ' + (r.room_type?.name || '')" :value="r.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="脏污等级">
          <el-radio-group v-model="createForm.dirt_level">
            <el-radio value="light">轻微</el-radio>
            <el-radio value="medium">一般</el-radio>
            <el-radio value="heavy">严重</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="优先级">
          <el-slider v-model="createForm.priority" :min="1" :max="10" show-stops />
        </el-form-item>
        <el-form-item label="预计时长">
          <el-input-number v-model="createForm.estimated_minutes" :min="15" :max="240" :step="15" /> 分钟
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="createForm.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="assignDialogVisible" :title="isReassignMode ? '重新分派保洁任务' : '分派保洁任务'" width="520px">
      <el-form :model="assignForm" label-width="100px">
        <el-form-item v-if="isReassignMode && currentTask" label="原保洁员">
          <el-tag type="warning">
            {{ currentTask.housekeeper?.real_name || currentTask.housekeeper?.username || '无' }}
          </el-tag>
          <span style="margin-left: 8px; color: #909399; font-size: 12px;">
            任务将被重新分派，原处理痕迹将被重置
          </span>
        </el-form-item>
        <el-form-item label="保洁员">
          <el-select v-model="assignForm.housekeeper_id" style="width: 100%" placeholder="请选择保洁员">
            <el-option 
              v-for="hk in housekeepersWithWorkload" 
              :key="hk.housekeeper.id" 
              :label="`${hk.housekeeper.real_name || hk.housekeeper.username} (待办:${hk.pending_count} 进行中:${hk.in_progress_count})`" 
              :value="hk.housekeeper.id" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="截止时间">
          <el-date-picker v-model="assignForm.deadline" type="datetime" style="width: 100%" placeholder="留空则自动计算" />
        </el-form-item>
        <el-form-item v-if="isReassignMode" label="改派说明">
          <el-input v-model="reassignRemark" type="textarea" :rows="2" placeholder="可选，填写改派原因..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleAssignOrReassign">
          {{ isReassignMode ? '确认改派' : '确认分派' }}
        </el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="completeDialogVisible" title="完成保洁" width="480px">
      <el-form :model="completeForm" label-width="100px">
        <el-form-item label="完成备注">
          <el-input v-model="completeForm.remark" type="textarea" :rows="3" placeholder="请输入清洁完成情况..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="completeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleComplete">提交验收</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="acceptDialogVisible" title="保洁验收" width="520px">
      <el-form :model="acceptForm" label-width="100px">
        <el-form-item label="验收结果">
          <el-radio-group v-model="acceptForm.accept_result">
            <el-radio value="pass">通过</el-radio>
            <el-radio value="reject">不通过，打回重做</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="打回原因" v-if="acceptForm.accept_result === 'reject'">
          <el-input v-model="acceptForm.reject_reason" type="textarea" :rows="3" placeholder="请输入打回原因..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="acceptDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleAccept">确认</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="workloadDialogVisible" title="保洁员工作量" width="600px">
      <el-table :data="housekeepersWithWorkload" size="small" border>
        <el-table-column prop="housekeeper.real_name" label="保洁员" width="120">
          <template #default="{ row }">{{ row.housekeeper.real_name || row.housekeeper.username }}</template>
        </el-table-column>
        <el-table-column prop="housekeeper.phone" label="电话" width="140" />
        <el-table-column prop="pending_count" label="待办任务" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.pending_count > 3 ? 'danger' : 'warning'" size="small">{{ row.pending_count }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="in_progress_count" label="进行中" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.in_progress_count > 0 ? 'primary' : 'success'" size="small">{{ row.in_progress_count }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total_today" label="今日完成" width="100" align="center">
          <template #default="{ row }">
            <el-tag type="success" size="small">{{ row.total_today }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="工作负荷" width="180">
          <template #default="{ row }">
            <el-progress 
              :percentage="Math.min(100, (row.pending_count + row.in_progress_count * 2) * 12.5)" 
              :status="row.pending_count + row.in_progress_count > 4 ? 'exception' : ''"
            />
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button type="primary" @click="workloadDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, MagicStick, DataAnalysis, Refresh } from '@element-plus/icons-vue'
import {
  listTasks, createTask, assignTask, autoAssignTask, batchAutoAssign,
  startTask, completeTask, acceptTask, reassignTask, deleteTask,
  listHousekeepers, getHousekeepersWorkload
} from '../api/cleaningTask.js'
import { listRooms } from '../api/room.js'
import { useUserStore } from '../stores/user.js'

const userStore = useUserStore()
const loading = ref(false)
const list = ref([])
const rooms = ref([])
const housekeepers = ref([])
const housekeepersWithWorkload = ref([])

const filterStatus = ref('')
const filterDirtLevel = ref('')
const onlyOverdue = ref(false)

const createDialogVisible = ref(false)
const assignDialogVisible = ref(false)
const completeDialogVisible = ref(false)
const acceptDialogVisible = ref(false)
const workloadDialogVisible = ref(false)

const createForm = ref({ room_id: null, dirt_level: 'medium', priority: 5, estimated_minutes: 60, remark: '' })
const assignForm = ref({ housekeeper_id: null, deadline: null })
const completeForm = ref({ remark: '' })
const acceptForm = ref({ accept_result: 'pass', reject_reason: '' })
const reassignRemark = ref('')

let currentTask = null

const isHousekeeper = computed(() => userStore.userInfo?.role === 'housekeeper')
const isReassignMode = ref(false)

const filteredList = computed(() => {
  let result = list.value
  if (filterStatus.value) result = result.filter(t => t.status === filterStatus.value)
  if (filterDirtLevel.value) result = result.filter(t => t.dirt_level === filterDirtLevel.value)
  if (onlyOverdue.value) result = result.filter(t => t.is_overdue)
  return result
})

function statusText(s) {
  const map = { pending: '待分派', assigned: '已分派', in_progress: '进行中', for_check: '待验收', completed: '已完成', rejected: '已打回' }
  return map[s] || s
}
function statusType(s) {
  const map = { pending: 'info', assigned: 'warning', in_progress: 'primary', for_check: 'warning', completed: 'success', rejected: 'danger' }
  return map[s] || 'info'
}
function dirtLevelText(s) {
  const map = { light: '轻微', medium: '一般', heavy: '严重' }
  return map[s] || s
}
function dirtLevelType(s) {
  const map = { light: 'success', medium: 'warning', heavy: 'danger' }
  return map[s] || 'info'
}
function priorityType(p) {
  if (p >= 8) return 'danger'
  if (p >= 5) return 'warning'
  return 'success'
}
function formatDateTime(dt) {
  if (!dt) return ''
  return new Date(dt).toLocaleString('zh-CN', { hour12: false })
}
function canOperateTask(row) {
  if (isHousekeeper.value) {
    return row.housekeeper_id === userStore.userInfo?.id
  }
  return true
}

async function load() {
  loading.value = true
  try {
    list.value = await listTasks()
  } finally {
    loading.value = false
  }
}

async function loadRooms() {
  rooms.value = await listRooms()
}

async function loadHousekeepers() {
  housekeepers.value = await listHousekeepers()
}

async function loadWorkloadData() {
  try {
    housekeepersWithWorkload.value = await getHousekeepersWorkload()
  } catch (e) {
    console.error('加载保洁员工作量失败:', e)
  }
}

async function loadWorkload() {
  await loadWorkloadData()
  workloadDialogVisible.value = true
}

function openCreateDialog() {
  createForm.value = { room_id: null, dirt_level: 'medium', priority: 5, estimated_minutes: 60, remark: '' }
  createDialogVisible.value = true
}

async function handleCreate() {
  if (!createForm.value.room_id) {
    ElMessage.warning('请选择房间')
    return
  }
  await createTask(createForm.value)
  createDialogVisible.value = false
  ElMessage.success('创建成功')
  await load()
}

function openAssignDialog(row) {
  currentTask = row
  isReassignMode.value = false
  assignForm.value = { housekeeper_id: null, deadline: null }
  reassignRemark.value = ''
  loadWorkloadData().then(() => {
    assignDialogVisible.value = true
  })
}

function openReassignDialog(row) {
  currentTask = row
  isReassignMode.value = true
  assignForm.value = { housekeeper_id: null, deadline: null }
  reassignRemark.value = ''
  loadWorkloadData().then(() => {
    assignDialogVisible.value = true
  })
}

async function handleAssignOrReassign() {
  if (!assignForm.value.housekeeper_id) {
    ElMessage.warning('请选择保洁员')
    return
  }
  if (isReassignMode.value) {
    const submitData = { ...assignForm.value }
    if (reassignRemark.value) {
      submitData.remark = reassignRemark.value
    }
    await reassignTask(currentTask.id, submitData)
    ElMessage.success('改派成功，原处理痕迹已重置')
  } else {
    await assignTask(currentTask.id, assignForm.value)
    ElMessage.success('分派成功')
  }
  assignDialogVisible.value = false
  isReassignMode.value = false
  await load()
}

async function handleAutoAssign(row) {
  await ElMessageBox.confirm('确认自动分派该任务？', '提示', { type: 'info' })
  await autoAssignTask(row.id)
  ElMessage.success('自动分派成功')
  await load()
}

async function handleBatchAutoAssign() {
  await ElMessageBox.confirm('确认批量自动分派所有待分派任务？', '提示', { type: 'info' })
  const result = await batchAutoAssign()
  ElMessage.success(`批量分派完成：成功${result.success_count}个，失败${result.failed_count}个`)
  await load()
}

async function handleStart(row) {
  await ElMessageBox.confirm('确认开始该保洁任务？', '提示', { type: 'info' })
  await startTask(row.id)
  ElMessage.success('已开始')
  await load()
}

function openCompleteDialog(row) {
  currentTask = row
  completeForm.value = { remark: '' }
  completeDialogVisible.value = true
}

async function handleComplete() {
  await completeTask(currentTask.id, completeForm.value)
  completeDialogVisible.value = false
  ElMessage.success('已提交验收')
  await load()
}

function openAcceptDialog(row) {
  currentTask = row
  acceptForm.value = { accept_result: 'pass', reject_reason: '' }
  acceptDialogVisible.value = true
}

async function handleAccept() {
  if (acceptForm.value.accept_result === 'reject' && !acceptForm.value.reject_reason) {
    ElMessage.warning('请输入打回原因')
    return
  }
  await acceptTask(currentTask.id, acceptForm.value)
  acceptDialogVisible.value = false
  ElMessage.success(acceptForm.value.accept_result === 'pass' ? '验收通过' : '已打回重做')
  await load()
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确认删除该保洁任务？', '提示', { type: 'warning' })
  await deleteTask(row.id)
  ElMessage.success('删除成功')
  await load()
}

onMounted(async () => {
  await load()
  if (!isHousekeeper.value) {
    await loadRooms()
    await loadHousekeepers()
    await loadWorkloadData()
  }
})
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
.status-cell { display: flex; align-items: center; }
.overdue-text { color: #f56c6c; font-weight: 600; }
</style>
