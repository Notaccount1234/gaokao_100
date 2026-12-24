<template>
  <div>
    <div class="card">
      <div class="card-title">生成高考作文</div>
      <div v-if="error" class="alert alert-error">{{ error }}</div>
      <div class="form-group">
        <label class="form-label">作文题目 *</label>
        <input v-model="form.title" class="form-input" type="text" placeholder="例如：以'本手、妙手、俗手'为话题写一篇文章" :disabled="generating" />
      </div>
      <div class="form-group">
        <label class="form-label">作文要求 / 给定材料</label>
        <textarea v-model="form.requirements" class="form-textarea" placeholder="粘贴作文题目的完整材料和要求（选填，但建议填写以提升质量）" :disabled="generating"></textarea>
      </div>
      <div class="form-row">
        <div class="form-group">
          <label class="form-label">文体</label>
          <select v-model="form.style" class="form-select" :disabled="generating">
            <option value="议论">议论</option>
            <option value="记叙">记叙</option>
            <option value="抒情">抒情</option>
            <option value="散文">散文</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label">字数：{{ form.word_count }} 字</label>
          <input v-model.number="form.word_count" type="range" class="range-slider" min="600" max="1500" step="50" :disabled="generating" />
        </div>
      </div>
      <div class="form-group">
        <label class="form-label">创意程度：{{ (form.creativity_level * 100).toFixed(0) }}% （越高越富创意，越低越规范稳妥）</label>
        <input v-model.number="form.creativity_level" type="range" class="range-slider" min="0" max="1" step="0.1" :disabled="generating" />
      </div>
      <button class="btn btn-primary" @click="handleGenerate" :disabled="generating || !form.title.trim()">
        {{ generating ? '生成中...' : '开始生成' }}
      </button>
    </div>

    <div v-if="generating || thinking || essayText" class="card">
      <div v-if="thinking" class="thinking-panel">
        <div class="thinking-panel-label">
          <span>🧠 AI 思维过程</span>
          <span v-if="generating" class="loading-dots"></span>
        </div>
        <div class="thinking-content">{{ thinking }}</div>
      </div>

      <div v-if="essayText || generating" class="essay-output">
        <div v-if="essayTitle" class="essay-title-display">{{ essayTitle }}</div>
        <span :class="{ 'cursor-blink': generating }">{{ essayText }}</span>
      </div>

      <div v-if="done && finalWordCount" style="margin-top:16px;text-align:center;">
        <span class="tag tag-seal">共 {{ finalWordCount }} 字</span>
        <button class="btn btn-secondary" style="margin-left:12px" @click="$router.push('/history')">查看历史记录</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { generateEssayStream } from '../api'

const form = reactive({
  title: '',
  requirements: '',
  word_count: 800,
  style: '议论',
  creativity_level: 0.7,
})

const generating = ref(false)
const thinking = ref('')
const essayText = ref('')
const essayTitle = ref('')
const finalWordCount = ref(0)
const done = ref(false)
const error = ref('')

async function handleGenerate() {
  generating.value = true
  done.value = false
  thinking.value = ''
  essayText.value = ''
  essayTitle.value = ''
  finalWordCount.value = 0
  error.value = ''

  await generateEssayStream(
    { ...form },
    {
      onThinking: (content) => { thinking.value += content },
      onWriting: (content) => { essayText.value += content },
      onDone: (data) => {
        if (data.title) essayTitle.value = data.title
        if (data.content) essayText.value = data.content
        finalWordCount.value = data.word_count || 0
        done.value = true
        generating.value = false
      },
      onError: (detail) => {
        error.value = detail
        generating.value = false
      },
    }
  )
}
</script>
