<template>
  <div>
    <div class="card">
      <div class="card-title">作文智能评分</div>
      <p style="color:var(--ink-light);margin-bottom:20px;font-size:14px;">
        粘贴任意高考作文，AI将从立意、结构、语言、思想、创新五个维度进行满分100分的综合评分（每维度20分），并给出详细点评。
      </p>
      <div v-if="error" class="alert alert-error">{{ error }}</div>
      <div class="form-group">
        <label class="form-label">作文内容</label>
        <textarea v-model="content" class="form-textarea" style="min-height:200px;" placeholder="请在此粘贴需要评分的作文全文..." :disabled="scoring"></textarea>
      </div>
      <button class="btn btn-primary" @click="handleScore" :disabled="scoring || !content.trim()">
        {{ scoring ? '评分中...' : '开始评分' }}
      </button>
    </div>

    <div v-if="result" class="card">
      <div class="card-title">评分结果</div>
      <div class="score-total">{{ result.total_score }} 分</div>
      <div class="score-grid">
        <div v-for="(score, name) in result.dimensions" :key="name" class="score-card">
          <div class="score-card-name">{{ name }}</div>
          <div class="score-card-value">{{ score.score ?? score }}<span style="font-size:14px;color:var(--ink-light)">/20</span></div>
          <div class="score-card-comment" style="font-size:13px;color:var(--ink-light);margin-top:4px;">{{ score.comment }}</div>
        </div>
      </div>
      <div v-if="result.overall_comment" style="margin-top:20px;">
        <label class="form-label">点评</label>
        <div class="thinking-content" style="white-space:pre-wrap;">{{ result.overall_comment }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { essayApi } from '../api'

const content = ref('')
const scoring = ref(false)
const result = ref(null)
const error = ref('')

async function handleScore() {
  scoring.value = true
  error.value = ''
  result.value = null
  try {
    result.value = await essayApi.scoreAny(content.value)
  } catch (e) {
    error.value = e.message
  } finally {
    scoring.value = false
  }
}
</script>
