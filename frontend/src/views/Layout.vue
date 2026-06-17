<template>
  <el-container class="layout">
    <el-aside width="210px" class="aside">
      <div class="logo">
        <el-icon :size="22"><Hotel /></el-icon>
        <span>酒店管理系统</span>
      </div>
      <el-menu :default-active="route.path" router class="menu" background-color="#1a1a2e" text-color="#b0b0c0" active-text-color="#409eff">
        <el-menu-item index="/dashboard"><el-icon><Odometer /></el-icon><span>数据看板</span></el-menu-item>
        <el-menu-item index="/room-types"><el-icon><OfficeBuilding /></el-icon><span>房型管理</span></el-menu-item>
        <el-menu-item index="/rooms"><el-icon><House /></el-icon><span>房间管理</span></el-menu-item>
        <el-menu-item index="/guests"><el-icon><User /></el-icon><span>客户管理</span></el-menu-item>
        <el-menu-item index="/reservations"><el-icon><Calendar /></el-icon><span>预订管理</span></el-menu-item>
        <el-menu-item index="/check-ins"><el-icon><Key /></el-icon><span>入住管理</span></el-menu-item>
        <el-menu-item index="/cleaning-tasks"><el-icon><Brush /></el-icon><span>保洁任务</span></el-menu-item>
        <el-menu-item index="/charges"><el-icon><Goods /></el-icon><span>消费记录</span></el-menu-item>
        <el-menu-item index="/payments"><el-icon><Money /></el-icon><span>支付记录</span></el-menu-item>
        <el-menu-item index="/users" v-if="userStore.isAdmin"><el-icon><UserFilled /></el-icon><span>用户管理</span></el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span class="header-title">{{ pageTitle }}</span>
        <div class="header-right">
          <el-tag v-if="userStore.userInfo" size="small" effect="plain">{{ userStore.userInfo.real_name || userStore.userInfo.username }}</el-tag>
          <el-button size="small" @click="logout" text><el-icon><SwitchButton /></el-icon> 退出</el-button>
        </div>
      </el-header>
      <el-main class="main"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const pageTitle = computed(() => {
  const map = {
    '/dashboard': '数据看板',
    '/room-types': '房型管理',
    '/rooms': '房间管理',
    '/guests': '客户管理',
    '/reservations': '预订管理',
    '/check-ins': '入住管理',
    '/cleaning-tasks': '保洁任务',
    '/charges': '消费记录',
    '/payments': '支付记录',
    '/users': '用户管理',
  }
  return map[route.path] || '酒店管理系统'
})

function logout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout { height: 100vh; background: #f5f7fa; }
.aside { background: #1a1a2e; }
.logo { height: 56px; display: flex; align-items: center; gap: 10px; padding: 0 18px; color: #fff; font-size: 16px; font-weight: 600; border-bottom: 1px solid #2d2d44; }
.menu { border-right: none; }
.header { display: flex; align-items: center; justify-content: space-between; background: #fff; border-bottom: 1px solid #e4e7ed; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }
.header-title { font-size: 16px; font-weight: 600; color: #333; }
.header-right { display: flex; align-items: center; gap: 12px; }
.main { padding: 20px; overflow: auto; }
</style>
