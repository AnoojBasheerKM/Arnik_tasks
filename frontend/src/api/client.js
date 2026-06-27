import axios from 'axios'
import {
  clearAuth,
  getAccessToken,
  getRefreshToken,
  setAccessToken,
} from './authStorage'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
})

api.interceptors.request.use((config) => {
  const token = getAccessToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true
      const refresh = getRefreshToken()
      if (refresh) {
        try {
          const { data } = await axios.post('/auth/refresh', { refresh })
          setAccessToken(data.access)
          original.headers.Authorization = `Bearer ${data.access}`
          return api(original)
        } catch {
          clearAuth()
          window.location.href = '/login'
        }
      }
    }
    return Promise.reject(error)
  },
)

export default api
