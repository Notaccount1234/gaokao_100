import { defineStore } from 'pinia'
import { authApi } from '../api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || null,
    username: localStorage.getItem('username') || null,
    isAdmin: localStorage.getItem('isAdmin') === 'true',
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
  },
  actions: {
    init() {
      this.token = localStorage.getItem('token')
      this.username = localStorage.getItem('username')
      this.isAdmin = localStorage.getItem('isAdmin') === 'true'
    },
    async login(username, password) {
      const res = await authApi.login(username, password)
      this.token = res.access_token
      this.username = username
      this.isAdmin = res.is_admin || false
      localStorage.setItem('token', this.token)
      localStorage.setItem('username', this.username)
      localStorage.setItem('isAdmin', String(this.isAdmin))
    },
    async register(username, password) {
      await authApi.register(username, password)
      await this.login(username, password)
    },
    logout() {
      this.token = null
      this.username = null
      this.isAdmin = false
      localStorage.removeItem('token')
      localStorage.removeItem('username')
      localStorage.removeItem('isAdmin')
    },
  },
})
