<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增消费</el-button>
    </div>
    <el-table :data="list" size="small" border>
      <el-table-column prop="check_in_id" label="入住单号" width="100" />
      <el-table-column prop="item_name" label="项目" width="120" />
      <el-table-column prop="quantity" label="数量" width="80" />
      <el-table-column prop="unit_price" label="单价" width="100">
        <template #default="{ row }">¥{{ row.unit_price }}</template>
      </el-table-column>
      <el-table-column prop="amount" label="金额" width="100">
        <template #default="{ row }">¥{{ row.amount }}</template>
      </el-table-column>
      <el-table-column prop="charge_time" label="时间" width="160">
        <template #default="{ row }">{{ fmtDateTime(row.charge_time) }}</template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" />
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增消费" width="480px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="入住单">
          <el-select v-model="form.check_in_id" filterable style="width: 100%">
            <el-option v-for="c in activeCheckIns" :key="c.id" :label="c.id + ' ' + c.guest?.name + ' ' + c.room?.room_no" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="项目"><el-input v-model="form.item_name" /></el-form-item>
        <el-form-item label="数量"><el-input v-model="form.quantity" type="number" /></el-form-item>
        <el-form-item label="单价"><el-input v-model="form.unit_price" type="number" /></el-form-item>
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
import { listCharges, createCharge } from '../api/charge.js'
import { listCheckIns } from '../api/checkIn.js'

const list = ref([])
const activeCheckIns = ref([])
const dialogVisible = ref(false)
const form = ref({})

function fmtDateTime(d) {
  if (!d) return '-'
  return d.replace('T', ' ').substring(0, 16)
}

async function load() {
  list.value = await listCharges()
  const cis = await listCheckIns()
  activeCheckIns.value = cis.filter(c => c.status === 'active')
}

function openDialog() {
  form.value = { quantity: 1, unit_price: 0 }
  dialogVisible.value = true
}

async function submit() {
  await createCharge(form.value)
  dialogVisible.value = false
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
