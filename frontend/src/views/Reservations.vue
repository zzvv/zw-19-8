<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增预订</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="待确认" value="pending" />
        <el-option label="已确认" value="confirmed" />
        <el-option label="已入住" value="checked_in" />
        <el-option label="已取消" value="cancelled" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="reservation_no" label="预订号" width="150" />
      <el-table-column prop="guest.name" label="客户" width="100" />
      <el-table-column prop="room.room_no" label="房间" width="80" />
      <el-table-column prop="check_in_date" label="入住日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.check_in_date) }}</template>
      </el-table-column>
      <el-table-column prop="check_out_date" label="离店日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.check_out_date) }}</template>
      </el-table-column>
      <el-table-column prop="nights" label="晚数" width="60" />
      <el-table-column prop="total_amount" label="金额" width="100">
        <template #default="{ row }">¥{{ row.total_amount }}</template>
      </el-table-column>
      <el-table-column prop="source" label="来源" width="90" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" size="small" text type="primary" @click="confirm(row.id)">确认</el-button>
          <el-button v-if="row.status === 'pending' || row.status === 'confirmed'" size="small" text type="danger" @click="cancel(row.id)">取消</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增预订" width="520px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="客户">
          <el-select v-model="form.guest_id" filterable style="width: 100%">
            <el-option v-for="g in guests" :key="g.id" :label="g.name + ' ' + (g.phone || '')" :value="g.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="房间">
          <el-select v-model="form.room_id" style="width: 100%">
            <el-option v-for="r in availableRooms" :key="r.id" :label="r.room_no + ' ' + (r.room_type?.name || '')" :value="r.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="入住日期">
          <el-date-picker v-model="form.check_in_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="离店日期">
          <el-date-picker v-model="form.check_out_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="总金额">
          <el-input v-model="form.total_amount" type="number" />
        </el-form-item>
        <el-form-item label="来源">
          <el-select v-model="form.source" style="width: 100%">
            <el-option label="到店" value="walkin" />
            <el-option label="电话" value="phone" />
            <el-option label="OTA" value="ota" />
          </el-select>
        </el-form-item>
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
import { listReservations, createReservation, confirmReservation, cancelReservation } from '../api/reservation.js'
import { listGuests } from '../api/guest.js'
import { listRooms } from '../api/room.js'

const list = ref([])
const guests = ref([])
const availableRooms = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(r => r.status === filterStatus.value)
})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}
function statusText(s) {
  const map = { pending: '待确认', confirmed: '已确认', checked_in: '已入住', cancelled: '已取消' }
  return map[s] || s
}
function statusType(s) {
  const map = { pending: 'info', confirmed: 'success', checked_in: 'primary', cancelled: 'danger' }
  return map[s] || 'info'
}

async function load() {
  list.value = await listReservations()
  guests.value = await listGuests()
  const rooms = await listRooms()
  availableRooms.value = rooms.filter(r => r.status === 'available')
}

function openDialog() {
  form.value = { source: 'walkin' }
  dialogVisible.value = true
}

async function submit() {
  await createReservation(form.value)
  dialogVisible.value = false
  await load()
}

async function confirm(id) {
  await ElMessageBox.confirm('确认该预订？', '提示', { type: 'warning' })
  await confirmReservation(id)
  await load()
}

async function cancel(id) {
  await ElMessageBox.confirm('确认取消该预订？', '提示', { type: 'warning' })
  await cancelReservation(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
