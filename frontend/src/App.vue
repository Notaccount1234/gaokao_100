<template>
  <div id="app-root">
    <NavBar v-if="authStore.isLoggedIn" />
    <main class="main-content" :class="{ 'with-nav': authStore.isLoggedIn }">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'
import NavBar from './components/NavBar.vue'

const authStore = useAuthStore()
const router = useRouter()

onMounted(() => {
  authStore.init()
  if (!authStore.isLoggedIn && router.currentRoute.value.meta.requiresAuth) {
    router.push('/login')
  }
})
</script>
