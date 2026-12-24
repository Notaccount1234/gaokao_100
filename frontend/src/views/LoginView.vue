<template>
  <div class="login-container">
    <div class="login-card">
      <div class="login-title">高考作文生成系统</div>
      <div class="login-subtitle">AI驱动的智能作文创作平台</div>
      <div class="login-tabs">
        <div class="login-tab" :class="{ active: mode === 'login' }" @click="mode = 'login'">登录</div>
        <div class="login-tab" :class="{ active: mode === 'register' }" @click="mode = 'register'">注册</div>
      </div>
      <div v-if="error" class="alert alert-error">{{ error }}</div>
      <form @submit.prevent="handleSubmit">
        <div class="form-group">
          <label class="form-label">用户名</label>
          <input v-model="username" class="form-input" type="text" placeholder="请输入用户名" required autocomplete="username" />
        </div>
        <div class="form-group">
          <label class="form-label">密码</label>
          <input v-model="password" class="form-input" type="password" placeholder="请输入密码" required :autocomplete="mode === 'login' ? 'current-password' : 'new-password'" />
        </div>
        <button type="submit" class="btn btn-primary" style="width:100%" :disabled="loading">
          {{ loading ? '处理中...' : (mode === 'login' ? '登 录' : '注 册') }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()
const router = useRouter()

const mode = ref('login')
const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function handleSubmit() {
  error.value = ''
  loading.value = true
  try {
    if (mode.value === 'login') {
      await authStore.login(username.value, password.value)
    } else {
      await authStore.register(username.value, password.value)
    }
    router.push('/generate')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>
