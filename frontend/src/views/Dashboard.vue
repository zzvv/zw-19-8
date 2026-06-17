<template>
  <div class="dashboard">
    <el-row :gutter="16">
      <el-col :span="6" v-for="item in statCards" :key="item.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value" :style="{ color: item.color }">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-16">
      <el-col :span="24">
        <el-card>
          <template #header>房态概览</template>
          <div class="room-grid">
            <div v-for="r in roomStatus" :key="r.room_id" class="room-cell" :class="r.status">
              <div class="room-no">{{ r.room_no }}</div>
              <div class="room-type">{{ r.room_type_name }}</div>
              <div class="room-floor">{{ r.floor }}</div>
            </div>
          </div>
          <div class="legend">
            <span class="dot available"></span> 空闲
            <span class="dot occupied"></span> 入住
            <span class="dot cleaning"></span> 清洁
            <span class="dot maintenance"></span> 维修
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-16">
      <el-col :span="12">
        <el-card>
          <template #header>近期预订</template>
          <el-table :data="recentReservations" size="small">
            <el-table-column prop="reservation_no" label="预订号" width="150" />
            <el-table-column prop="guest.name" label="客户" width="100" />
            <el-table-column prop="room.room_no" label="房间" width="80" />
            <el-table-column prop="status" label="状态" width="90">
              <template #default="{ row }">
                <el-tag :type="resStatusType(row.status)" size="small">{{ resStatusText(row.status) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="total_amount" label="金额" width="90">
              <template #default="{ row }">¥{{ row.total_amount }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>今日收款</template>
          <el-table :data="todayPayments" size="small">
            <el-table-column prop="amount" label="金额" width="100">
              <template #default="{ row }">¥{{ row.amount }}</template>
            </el-table-column>
            <el-table-column prop="payment_method" label="支付方式" width="100">
              <template #default="{ row }">{{ payMethodText(row.payment_method) }}</template>
            </el-table-column>
            <el-table-column prop="remark" label="备注" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getDashboard } from '../api/dashboard.js'

const statCards = ref([])
const roomStatus = ref([])
const recentReservations = ref([])
const todayPayments = ref([])

function resStatusText(s) {
  const map = { pending: '待确认', confirmed: '已确认', checked_in: '已入住', cancelled: '已取消' }
  return map[s] || s
}
function resStatusType(s) {
  const map = { pending: 'info', confirmed: 'success', checked_in: 'primary', cancelled: 'danger' }
  return map[s] || 'info'
}
function payMethodText(m) {
  const map = { cash: '现金', wechat: '微信', alipay: '支付宝', card: '刷卡' }
  return map[m] || m
}

onMounted(async () => {
  const data = await getDashboard()
  const s = data.stats
  statCards.value = [
    { label: '房间总数', value: s.total_rooms, color: '#409eff' },
    { label: '空闲房间', value: s.available_rooms, color: '#67c23a' },
    { label: '入住房间', value: s.occupied_rooms, color: '#e6a23c' },
    { label: '今日入住', value: s.today_checkins, color: '#409eff' },
    { label: '今日退房', value: s.today_checkouts, color: '#909399' },
    { label: '待确认预订', value: s.pending_reservations, color: '#f56c6c' },
    { label: '清洁中', value: s.cleaning_rooms, color: '#67c23a' },
    { label: '今日营收', value: '¥' + (s.today_revenue || 0).toFixed(2), color: '#f56c6c' },
  ]
  roomStatus.value = data.room_status || []
  recentReservations.value = data.recent_reservations || []
  todayPayments.value = data.today_payments || []
})
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-value { font-size: 24px; font-weight: 700; }
.stat-label { font-size: 13px; color: #666; margin-top: 6px; }
.mt-16 { margin-top: 16px; }
.room-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(100px, 1fr)); gap: 10px; }
.room-cell { border-radius: 8px; padding: 12px 8px; text-align: center; color: #fff; }
.room-cell .room-no { font-size: 16px; font-weight: 700; }
.room-cell .room-type { font-size: 11px; margin-top: 4px; opacity: 0.9; }
.room-cell .room-floor { font-size: 11px; opacity: 0.8; }
.room-cell.available { background: #67c23a; }
.room-cell.occupied { background: #e6a23c; }
.room-cell.cleaning { background: #409eff; }
.room-cell.maintenance { background: #f56c6c; }
.legend { margin-top: 12px; display: flex; gap: 16px; align-items: center; font-size: 13px; color: #666; }
.dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; margin-right: 4px; }
.dot.available { background: #67c23a; }
.dot.occupied { background: #e6a23c; }
.dot.cleaning { background: #409eff; }
.dot.maintenance { background: #f56c6c; }
</style>
