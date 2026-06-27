import { createContext, useContext, useMemo, useState } from 'react'
import { clearAuth, getStoredUser, saveAuth } from '../api/authStorage'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => getStoredUser())

  const login = (payload) => {
    setUser(saveAuth(payload))
  }

  const logout = () => {
    clearAuth()
    setUser(null)
  }

  const value = useMemo(() => ({ user, login, logout }), [user])

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}
