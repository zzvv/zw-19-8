<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增客户</el-button>
      <el-input v-model="search" placeholder="搜索姓名/电话/身份证" clearable style="width: 220px; margin-left: 12px;" @keyup.enter="load" />
    </div>
    <el-table :data="list" size="small" border>
      <el-table-column prop="name" label="姓名" width="100" />
      <el-table-column prop="phone" label="电话" width="130" />
      <el-table-column prop="id_card" label="身份证号" width="170" />
      <el-table-column prop="member_level" label="会员等级" width="100">
        <template #default="{ row }">
          <el-tag :type="memberType(row.member_level)" size="small">{{ memberText(row.member_level) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑客户' : '新增客户'" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="身份证"><el-input v-model="form.id_card" /></el-form-item>
        <el-form-item label="会员等级">
          <el-select v-model="form.member_level" style="width: 100%">
            <el-option label="普通" value="normal" />
            <el-option label="银卡" value="silver" />
            <el-option label="金卡" value="gold" />
            <el-option label="铂金" value="platinum" />
          </el-select>
        </el-form-item>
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
import { ElMessage, ElMessageBox } from 'element-plus'
import { listGuests, createGuest, updateGuest, deleteGuest } from '../api/guest.js'

const list = ref([])
const search = ref('')
const dialogVisible = ref(false)
const form = ref({})

function memberText(l) {
  const map = { normal: '普通', silver: '银卡', gold: '金卡', platinum: '铂金' }
  return map[l] || l
}
function memberType(l) {
  const map = { normal: 'info', silver: '', gold: 'warning', platinum: 'danger' }
  return map[l] || 'info'
}

async function load() {
  list.value = await listGuests({ q: search.value })
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { member_level: 'normal' }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateGuest(data.id, data)
  } else {
    await createGuest(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该客户？', '提示', { type: 'warning' })
  await deleteGuest(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
