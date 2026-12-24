const BASE_URL = '/api'

function getToken() {
  return localStorage.getItem('token')
}

async function request(url, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) }
  const token = getToken()
  if (token) headers['Authorization'] = `Bearer ${token}`
  const res = await fetch(`${BASE_URL}${url}`, { ...options, headers })
  if (!res.ok) {
    let detail = '请求失败'
    try { const err = await res.json(); detail = err.detail || detail } catch {}
    throw new Error(detail)
  }
  if (res.status === 204) return null
  return res.json()
}

export const authApi = {
  register: (username, password) => request('/auth/register', {
    method: 'POST', body: JSON.stringify({ username, password })
  }),
  login: (username, password) => request('/auth/login', {
    method: 'POST', body: JSON.stringify({ username, password })
  }),
}

export const essayApi = {
  list: () => request('/essays/'),
  get: (id) => request(`/essays/${id}`),
  delete: (id) => request(`/essays/${id}`, { method: 'DELETE' }),
  score: (id, content) => request(`/essays/${id}/score`, {
    method: 'POST', body: JSON.stringify({ content })
  }),
  scoreAny: (content) => request('/essays/score', {
    method: 'POST', body: JSON.stringify({ content })
  }),
}

export const adminApi = {
  users: () => request('/admin/users'),
  deleteUser: (id) => request(`/admin/users/${id}`, { method: 'DELETE' }),
}

/**
 * SSE streaming for essay generation.
 * @param {Object} payload - { title, requirements, word_count, style, creativity_level }
 * @param {Object} handlers - { onThinking, onWriting, onDone, onError }
 */
export async function generateEssayStream(payload, handlers) {
  const { onThinking, onWriting, onDone, onError } = handlers
  try {
    const res = await fetch(`${BASE_URL}/essays/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getToken()}`,
      },
      body: JSON.stringify(payload),
    })

    if (!res.ok) {
      let detail = '生成失败'
      try { const err = await res.json(); detail = err.detail || detail } catch {}
      onError(detail)
      return
    }

    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })

      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      let currentEvent = null
      for (const line of lines) {
        if (line.startsWith('event:')) {
          currentEvent = line.slice(6).trim()
        } else if (line.startsWith('data:')) {
          const dataStr = line.slice(5).trim()
          if (!dataStr) continue
          let data
          try { data = JSON.parse(dataStr) } catch { data = { content: dataStr } }
          if (currentEvent === 'thinking' && onThinking) onThinking(data.content || '')
          else if (currentEvent === 'writing' && onWriting) onWriting(data.content || '')
          else if (currentEvent === 'done' && onDone) onDone(data)
          else if (currentEvent === 'error' && onError) onError(data.detail || '生成出错')
          currentEvent = null
        }
      }
    }
  } catch (e) {
    if (onError) onError(e.message)
  }
}
