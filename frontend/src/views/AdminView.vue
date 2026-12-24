<template>
  <div>
    <div class="card">
      <div class="card-title">用户管理</div>
      <div v-if="error" class="alert alert-error">{{ error }}</div>
      <div v-if="loading" class="empty-state">
        <div class="empty-state-icon">⏳</div>
        <p>加载中...</p>
      </div>
      <table v-else class="admin-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>用户名</th>
            <th>角色</th>
            <th>作文数</th>
            <th>注册时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.id }}</td>
            <td>{{ user.username }}</td>
            <td>
              <span v-if="user.is_admin" class="tag tag-seal">管理员</span>
              <span v-else class="tag">普通用户</span>
            </td>
            <td>{{ user.essay_count }}</td>
            <td>{{ formatDate(user.created_at) }}</td>
            <td>
              <button v-if="!user.is_admin" class="btn-danger" @click="confirmDeleteUser(user)">删除</button>
              <span v-else style="color:var(--ink-light);font-size:13px;">—</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="deleteTarget" class="modal-overlay" @click.self="deleteTarget = null">
      <div class="modal" style="max-width:400px;">
        <div class="modal-header">
          <div class="modal-title">确认删除用户</div>
          <button class="modal-close" @click="deleteTarget = null">&times;</button>
        </div>
        <div class="modal-body">
          <p>确定要删除用户 "{{ deleteTarget.username }}" 及其所有作文吗？此操作不可撤销。</p>
          <div style="display:flex;gap:12px;margin-top:20px;justify-content:flex-end;">
            <button class="btn btn-secondary" @click="deleteTarget = null">取消</button>
            <button class="btn btn-primary" @click="doDeleteUser">确认删除</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '../api'

const users = ref([])
const loading = ref(true)
const error = ref('')
const deleteTarget = ref(null)

onMounted(async () => {
  await loadUsers()
})

async function loadUsers() {
  loading.value = true
  error.value = ''
  try {
    users.value = await adminApi.users()
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function confirmDeleteUser(user) {
  deleteTarget.value = user
}

async function doDeleteUser() {
  try {
    await adminApi.deleteUser(deleteTarget.value.id)
    users.value = users.value.filter(u => u.id !== deleteTarget.value.id)
    deleteTarget.value = null
  } catch (e) {
    error.value = e.message
  }
}

function formatDate(s) {
  if (!s) return ''
  const d = new Date(s)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}
</script>
