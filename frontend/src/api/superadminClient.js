import axios from 'axios'

const TOKEN_KEY = 'saas_superadmin_access'

const superadminApi = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
})

superadminApi.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export function saveSuperAdminAuth(payload) {
  localStorage.setItem(TOKEN_KEY, payload.tokens.access)
  localStorage.setItem('saas_superadmin_refresh', payload.tokens.refresh)
  localStorage.setItem('saas_superadmin_user', JSON.stringify({ username: payload.username }))
}

export function clearSuperAdminAuth() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem('saas_superadmin_refresh')
  localStorage.removeItem('saas_superadmin_user')
}

export function getSuperAdminUser() {
  try {
    const raw = localStorage.getItem('saas_superadmin_user')
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export default superadminApi
