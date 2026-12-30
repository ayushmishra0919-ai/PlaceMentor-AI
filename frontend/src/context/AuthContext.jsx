import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import api from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('pm_user')
      return saved ? JSON.parse(saved) : null
    } catch {
      return null
    }
  })
  const [token, setToken] = useState(() => localStorage.getItem('pm_token'))
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('pm_token')))

  const refreshUser = useCallback(async () => {
    const activeToken = localStorage.getItem('pm_token')
    if (!activeToken) {
      setUser(null)
      setLoading(false)
      return null
    }
    try {
      const res = await api.get('/auth/me')
      setUser(res.data.user)
      localStorage.setItem('pm_user', JSON.stringify(res.data.user))
      return res.data.user
    } catch {
      localStorage.removeItem('pm_token')
      localStorage.removeItem('pm_user')
      setToken(null)
      setUser(null)
      return null
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    if (token) {
      refreshUser()
    } else {
      setLoading(false)
    }
  }, [token, refreshUser])

  const login = async (email, password) => {
    const res = await api.post('/auth/login', { email, password })
    const { access_token, user: userData } = res.data
    localStorage.setItem('pm_token', access_token)
    localStorage.setItem('pm_user', JSON.stringify(userData))
    setToken(access_token)
    setUser(userData)
    return userData
  }

  const register = async (payload) => {
    const res = await api.post('/auth/register', payload)
    const { access_token, user: userData } = res.data
    localStorage.setItem('pm_token', access_token)
    localStorage.setItem('pm_user', JSON.stringify(userData))
    setToken(access_token)
    setUser(userData)
    return userData
  }

  const logout = async () => {
    try {
      if (token) {
        await api.post('/auth/logout')
      }
    } catch {
      // Ignore network errors during logout cleanup
    } finally {
      localStorage.removeItem('pm_token')
      localStorage.removeItem('pm_user')
      setToken(null)
      setUser(null)
    }
  }

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
