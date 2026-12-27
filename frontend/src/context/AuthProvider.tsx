import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'

import { AuthContext } from './AuthContext'
import { authApi } from '../api/auth'
import { TOKEN_KEY } from '../api/client'

import type {
  User,
  LoginRequest,
  RegisterRequest,
} from '../types'

export function AuthProvider({
  children,
}: {
  children: ReactNode
}) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true

    const initializeAuth = async () => {
      const token = sessionStorage.getItem(TOKEN_KEY)

      if (!token) {
        if (active) setLoading(false)
        return
      }

      try {
        const profile = await authApi.getProfile()

        if (active) setUser(profile)
      } catch {
        sessionStorage.removeItem(TOKEN_KEY)

        if (active) setUser(null)
      } finally {
        if (active) setLoading(false)
      }
    }

    const handleUnauthorized = () => {
      setUser(null)
      setLoading(false)
    }

    window.addEventListener(
      'twiggy:unauthorized',
      handleUnauthorized
    )

    void initializeAuth()

    return () => {
      active = false

      window.removeEventListener(
        'twiggy:unauthorized',
        handleUnauthorized
      )
    }
  }, [])

  const refreshProfile = async () => {
    const profile = await authApi.getProfile()
    setUser(profile)
  }

  const login = async (data: LoginRequest) => {
    const response = await authApi.login(data)

    sessionStorage.setItem(
      TOKEN_KEY,
      response.token
    )

    try {
      await refreshProfile()
    } catch (error) {
      sessionStorage.removeItem(TOKEN_KEY)
      setUser(null)
      throw error
    }
  }

  const register = async (data: RegisterRequest) => {
    const response = await authApi.register(data)

    sessionStorage.setItem(
      TOKEN_KEY,
      response.token
    )

    try {
      await refreshProfile()
    } catch (error) {
      sessionStorage.removeItem(TOKEN_KEY)
      setUser(null)
      throw error
    }
  }

  const logout = () => {
    sessionStorage.removeItem(TOKEN_KEY)
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}