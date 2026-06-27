import { createContext, useContext, useState } from 'react'
import { clearSuperAdminAuth, getSuperAdminUser, saveSuperAdminAuth } from '../api/superadminClient'

const SuperAdminContext = createContext(null)

export function SuperAdminProvider({ children }) {
  const [admin, setAdmin] = useState(getSuperAdminUser)

  const login = (data) => {
    saveSuperAdminAuth(data)
    setAdmin({ username: data.username })
  }

  const logout = () => {
    clearSuperAdminAuth()
    setAdmin(null)
  }

  return (
    <SuperAdminContext.Provider value={{ admin, login, logout }}>
      {children}
    </SuperAdminContext.Provider>
  )
}

export function useSuperAdmin() {
  return useContext(SuperAdminContext)
}
