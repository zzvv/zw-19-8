<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()" v-if="userStore.isAdmin || userStore.userInfo?.role === 'manager'">新增房间</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="空闲" value="available" />
        <el-option label="入住" value="occupied" />
        <el-option label="清洁" value="cleaning" />
        <el-option label="维修" value="maintenance" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="room_no" label="房间号" width="100" />
      <el-table-column prop="room_type.name" label="房型" width="120" />
      <el-table-column prop="floor" label="楼层" width="80" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑房间' : '新增房间'" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="房间号"><el-input v-model="form.room_no" /></el-form-item>
        <el-form-item label="房型">
          <el-select v-model="form.room_type_id" style="width: 100%">
            <el-option v-for="t in roomTypes" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="楼层"><el-input v-model="form.floor" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listRooms, createRoom, updateRoom, deleteRoom } from '../api/room.js'
import { listRoomTypes } from '../api/roomType.js'
import { useUserStore } from '../stores/user.js'

const userStore = useUserStore()
const list = ref([])
const roomTypes = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(r => r.status === filterStatus.value)
})

function statusText(s) {
  const map = { available: '空闲', occupied: '入住', cleaning: '清洁', maintenance: '维修' }
  return map[s] || s
}
function statusType(s) {
  const map = { available: 'success', occupied: 'warning', cleaning: 'primary', maintenance: 'danger' }
  return map[s] || 'info'
}

async function load() {
  list.value = await listRooms()
  roomTypes.value = await listRoomTypes()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : {}
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateRoom(data.id, data)
  } else {
    await createRoom(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该房间？', '提示', { type: 'warning' })
  await deleteRoom(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
