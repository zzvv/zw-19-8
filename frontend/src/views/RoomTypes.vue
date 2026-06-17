<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()" v-if="userStore.isAdmin || userStore.userInfo?.role === 'manager'">新增房型</el-button>
    </div>
    <el-table :data="list" size="small" border>
      <el-table-column prop="name" label="房型名称" width="120" />
      <el-table-column prop="base_price" label="基础房价" width="100">
        <template #default="{ row }">¥{{ row.base_price }}</template>
      </el-table-column>
      <el-table-column prop="area" label="面积(m²)" width="90" />
      <el-table-column prop="bed_type" label="床型" width="120" />
      <el-table-column prop="capacity" label="容纳人数" width="90" />
      <el-table-column prop="amenities" label="设施" />
      <el-table-column prop="description" label="描述" />
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">禁用</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑房型' : '新增房型'" width="520px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="房型名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="基础房价"><el-input v-model="form.base_price" type="number" /></el-form-item>
        <el-form-item label="面积"><el-input v-model="form.area" type="number" /></el-form-item>
        <el-form-item label="床型"><el-input v-model="form.bed_type" /></el-form-item>
        <el-form-item label="容纳人数"><el-input v-model="form.capacity" type="number" /></el-form-item>
        <el-form-item label="设施"><el-input v-model="form.amenities" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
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
import { listRoomTypes, createRoomType, updateRoomType, deleteRoomType } from '../api/roomType.js'
import { useUserStore } from '../stores/user.js'

const userStore = useUserStore()
const list = ref([])
const dialogVisible = ref(false)
const form = ref({})

async function load() {
  list.value = await listRoomTypes()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { capacity: 2 }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateRoomType(data.id, data)
  } else {
    await createRoomType(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认禁用该房型？', '提示', { type: 'warning' })
  await deleteRoomType(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
