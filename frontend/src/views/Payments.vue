<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增支付</el-button>
    </div>
    <el-table :data="list" size="small" border>
      <el-table-column prop="check_in_id" label="入住单号" width="100" />
      <el-table-column prop="amount" label="金额" width="100">
        <template #default="{ row }">¥{{ row.amount }}</template>
      </el-table-column>
      <el-table-column prop="payment_method" label="支付方式" width="100">
        <template #default="{ row }">{{ payText(row.payment_method) }}</template>
      </el-table-column>
      <el-table-column prop="pay_time" label="时间" width="160">
        <template #default="{ row }">{{ fmtDateTime(row.pay_time) }}</template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" />
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增支付" width="480px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="入住单">
          <el-select v-model="form.check_in_id" filterable style="width: 100%">
            <el-option v-for="c in activeCheckIns" :key="c.id" :label="c.id + ' ' + c.guest?.name + ' ' + c.room?.room_no" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="金额"><el-input v-model="form.amount" type="number" /></el-form-item>
        <el-form-item label="支付方式">
          <el-select v-model="form.payment_method" style="width: 100%">
            <el-option label="现金" value="cash" />
            <el-option label="微信" value="wechat" />
            <el-option label="支付宝" value="alipay" />
            <el-option label="刷卡" value="card" />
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
import { ref, onMounted } from 'vue'
import { listPayments, createPayment } from '../api/payment.js'
import { listCheckIns } from '../api/checkIn.js'

const list = ref([])
const activeCheckIns = ref([])
const dialogVisible = ref(false)
const form = ref({})

function fmtDateTime(d) {
  if (!d) return '-'
  return d.replace('T', ' ').substring(0, 16)
}
function payText(m) {
  const map = { cash: '现金', wechat: '微信', alipay: '支付宝', card: '刷卡' }
  return map[m] || m
}

async function load() {
  list.value = await listPayments()
  const cis = await listCheckIns()
  activeCheckIns.value = cis.filter(c => c.status === 'active')
}

function openDialog() {
  form.value = { payment_method: 'cash' }
  dialogVisible.value = true
}

async function submit() {
  await createPayment(form.value)
  dialogVisible.value = false
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
