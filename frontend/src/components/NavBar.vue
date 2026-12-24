<template>
  <nav class="navbar">
    <div class="navbar-brand">
      <span class="seal">高考</span>
      <span>作文生成系统</span>
    </div>
    <div class="navbar-links">
      <router-link to="/generate" class="navbar-link" :class="{ active: $route.path === '/generate' }">生成作文</router-link>
      <router-link to="/history" class="navbar-link" :class="{ active: $route.path === '/history' }">历史记录</router-link>
      <router-link to="/score" class="navbar-link" :class="{ active: $route.path === '/score' }">作文评分</router-link>
      <router-link v-if="authStore.isAdmin" to="/admin" class="navbar-link" :class="{ active: $route.path === '/admin' }">用户管理</router-link>
    </div>
    <div class="navbar-user">
      <span class="username">{{ authStore.username }}</span>
      <button class="btn-logout" @click="handleLogout">退出</button>
    </div>
  </nav>
</template>

<script setup>
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>
