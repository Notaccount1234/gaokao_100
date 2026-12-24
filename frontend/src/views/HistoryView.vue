<template>
  <div>
    <div class="card">
      <div class="card-title">历史记录</div>
      <div v-if="error" class="alert alert-error">{{ error }}</div>
      <div v-if="loading" class="empty-state">
        <div class="empty-state-icon">⏳</div>
        <p>加载中...</p>
      </div>
      <div v-else-if="essays.length === 0" class="empty-state">
        <div class="empty-state-icon">📝</div>
        <p>暂无作文记录，去生成一篇吧！</p>
      </div>
      <div v-else class="essay-list">
        <div v-for="essay in essays" :key="essay.id" class="essay-item" @click="openEssay(essay.id)">
          <div class="essay-item-info">
            <div class="essay-item-title">{{ essay.title }}</div>
            <div class="essay-item-meta">
              <span class="tag tag-seal">{{ essay.style }}</span>
              <span>{{ essay.word_count }} 字</span>
              <span>{{ formatDate(essay.created_at) }}</span>
            </div>
          </div>
          <button class="btn-danger" @click.stop="confirmDelete(essay)">删除</button>
        </div>
      </div>
    </div>

    <div v-if="selectedEssay" class="modal-overlay" @click.self="selectedEssay = null">
      <div class="modal">
        <div class="modal-header">
          <div class="modal-title">{{ selectedEssay.title }}</div>
          <button class="modal-close" @click="selectedEssay = null">&times;</button>
        </div>
        <div class="modal-body">
          <div class="essay-item-meta" style="margin-bottom:16px;">
            <span class="tag tag-seal">{{ selectedEssay.style }}</span>
            <span>{{ selectedEssay.word_count }} 字</span>
            <span>{{ formatDate(selectedEssay.created_at) }}</span>
          </div>
          <div class="essay-output" style="min-height:auto;">
            <div class="essay-title-display">{{ selectedEssay.title }}</div>
            {{ selectedEssay.content }}
          </div>
        </div>
      </div>
    </div>

    <div v-if="deleteTarget" class="modal-overlay" @click.self="deleteTarget = null">
      <div class="modal" style="max-width:400px;">
        <div class="modal-header">
          <div class="modal-title">确认删除</div>
          <button class="modal-close" @click="deleteTarget = null">&times;</button>
        </div>
        <div class="modal-body">
          <p>确定要删除《{{ deleteTarget.title }}》吗？此操作不可撤销。</p>
          <div style="display:flex;gap:12px;margin-top:20px;justify-content:flex-end;">
            <button class="btn btn-secondary" @click="deleteTarget = null">取消</button>
            <button class="btn btn-primary" @click="doDelete">确认删除</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { essayApi } from '../api'

const essays = ref([])
const loading = ref(true)
const error = ref('')
const selectedEssay = ref(null)
const deleteTarget = ref(null)

onMounted(async () => {
  await loadEssays()
})

async function loadEssays() {
  loading.value = true
  error.value = ''
  try {
    essays.value = await essayApi.list()
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

async function openEssay(id) {
  try {
    selectedEssay.value = await essayApi.get(id)
  } catch (e) {
    error.value = e.message
  }
}

function confirmDelete(essay) {
  deleteTarget.value = essay
}

async function doDelete() {
  try {
    await essayApi.delete(deleteTarget.value.id)
    essays.value = essays.value.filter(e => e.id !== deleteTarget.value.id)
    deleteTarget.value = null
  } catch (e) {
    error.value = e.message
  }
}

function formatDate(s) {
  if (!s) return ''
  const d = new Date(s)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}
</script>
