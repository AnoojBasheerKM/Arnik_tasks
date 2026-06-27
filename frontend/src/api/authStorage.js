const USER_KEY = 'saas_user'
const ACCESS_TOKEN_KEY = 'saas_access_token'
const REFRESH_TOKEN_KEY = 'saas_refresh_token'

function readUser() {
  const stored = localStorage.getItem(USER_KEY)
  if (!stored) return null

  try {
    const parsed = JSON.parse(stored)
    if (parsed && typeof parsed === 'object' && parsed.email) {
      return parsed
    }
  } catch {
    // Corrupt or non-JSON value from another app / old data
  }

  localStorage.removeItem(USER_KEY)
  return null
}

export function getStoredUser() {
  return readUser()
}

export function saveAuth(payload) {
  localStorage.setItem(ACCESS_TOKEN_KEY, payload.tokens.access)
  localStorage.setItem(REFRESH_TOKEN_KEY, payload.tokens.refresh)
  const profile = {
    company_id: payload.company_id,
    company_name: payload.company_name,
    user_id: payload.user_id,
    email: payload.email,
    role: payload.role,
  }
  localStorage.setItem(USER_KEY, JSON.stringify(profile))
  return profile
}

export function clearAuth() {
  localStorage.removeItem(USER_KEY)
  localStorage.removeItem(ACCESS_TOKEN_KEY)
  localStorage.removeItem(REFRESH_TOKEN_KEY)
}

export function getAccessToken() {
  return localStorage.getItem(ACCESS_TOKEN_KEY)
}

export function getRefreshToken() {
  return localStorage.getItem(REFRESH_TOKEN_KEY)
}

export function setAccessToken(token) {
  localStorage.setItem(ACCESS_TOKEN_KEY, token)
}
