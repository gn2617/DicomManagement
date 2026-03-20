import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

export const useAuthStore = defineStore('auth', () => {
  const accessToken = ref(localStorage.getItem('access_token') || null)
  const refreshToken = ref(localStorage.getItem('refresh_token') || null)
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isLoggedIn = computed(() => !!accessToken.value)
  const role = computed(() => user.value?.role || null)
  const isAdmin = computed(() => role.value === 'admin')
  const canUpload = computed(() =>
    ['admin', 'radiologist', 'technician'].includes(role.value)
  )
  const canEdit = computed(() =>
    ['admin', 'radiologist'].includes(role.value)
  )
  const canDelete = computed(() =>
    ['admin', 'radiologist'].includes(role.value)
  )

  async function login(username, password) {
    const params = new URLSearchParams()
    params.append('username', username)
    params.append('password', password)

    const res = await axios.post('/api/auth/login', params, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })

    accessToken.value = res.data.access_token
    refreshToken.value = res.data.refresh_token
    localStorage.setItem('access_token', res.data.access_token)
    localStorage.setItem('refresh_token', res.data.refresh_token)

    // Fetch current user info
    const me = await axios.get('/api/auth/me', {
      headers: { Authorization: `Bearer ${res.data.access_token}` },
    })
    user.value = me.data
    localStorage.setItem('user', JSON.stringify(me.data))

    return me.data
  }

  async function refresh() {
    try {
      const res = await axios.post('/api/auth/refresh', {
        refresh_token: refreshToken.value,
      })
      accessToken.value = res.data.access_token
      refreshToken.value = res.data.refresh_token
      localStorage.setItem('access_token', res.data.access_token)
      localStorage.setItem('refresh_token', res.data.refresh_token)
      return true
    } catch {
      logout()
      return false
    }
  }

  function logout() {
    accessToken.value = null
    refreshToken.value = null
    user.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
  }

  return {
    accessToken,
    refreshToken,
    user,
    isLoggedIn,
    role,
    isAdmin,
    canUpload,
    canEdit,
    canDelete,
    login,
    refresh,
    logout,
  }
})
