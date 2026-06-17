<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">登记入住</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="在住" value="active" />
        <el-option label="已结账" value="completed" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="id" label="入住单号" width="90" />
      <el-table-column prop="guest.name" label="客户" width="100" />
      <el-table-column prop="room.room_no" label="房间" width="80" />
      <el-table-column prop="check_in_time" label="入住时间" width="160">
        <template #default="{ row }">{{ fmtDateTime(row.check_in_time) }}</template>
      </el-table-column>
      <el-table-column prop="check_out_time" label="退房时间" width="160">
        <template #default="{ row }">{{ fmtDateTime(row.check_out_time) }}</template>
      </el-table-column>
      <el-table-column prop="deposit" label="押金" width="100">
        <template #default="{ row }">¥{{ row.deposit }}</template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'primary' : 'success'" size="small">{{ row.status === 'active' ? '在住' : '已结账' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button v-if="row.status === 'active'" size="small" text type="success" @click="doCheckout(row.id)">退房</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="登记入住" width="480px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="关联预订">
          <el-select v-model="form.reservation_id" clearable style="width: 100%">
            <el-option v-for="r in confirmedReservations" :key="r.id" :label="r.reservation_no + ' ' + r.guest.name" :value="r.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="客户">
          <el-select v-model="form.guest_id" filterable style="width: 100%">
            <el-option v-for="g in guests" :key="g.id" :label="g.name" :value="g.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="房间">
          <el-select v-model="form.room_id" style="width: 100%">
            <el-option v-for="r in availableRooms" :key="r.id" :label="r.room_no + ' ' + (r.room_type?.name || '')" :value="r.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="押金">
          <el-input v-model="form.deposit" type="number" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">确认入住</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listCheckIns, createCheckIn, checkout } from '../api/checkIn.js'
import { listGuests } from '../api/guest.js'
import { listRooms } from '../api/room.js'
import { listReservations } from '../api/reservation.js'

const list = ref([])
const guests = ref([])
const availableRooms = ref([])
const reservations = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(i => i.status === filterStatus.value)
})

const confirmedReservations = computed(() => {
  return reservations.value.filter(r => r.status === 'confirmed')
})

function fmtDateTime(d) {
  if (!d) return '-'
  return d.replace('T', ' ').substring(0, 16)
}

async function load() {
  list.value = await listCheckIns()
  guests.value = await listGuests()
  const rooms = await listRooms()
  availableRooms.value = rooms.filter(r => r.status === 'available')
  reservations.value = await listReservations()
}

function openDialog() {
  form.value = { deposit: 0 }
  dialogVisible.value = true
}

async function submit() {
  await createCheckIn(form.value)
  dialogVisible.value = false
  await load()
}

async function doCheckout(id) {
  await ElMessageBox.confirm('确认退房？', '提示', { type: 'warning' })
  await checkout(id)
  ElMessage.success('退房成功')
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
