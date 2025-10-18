import axios from 'axios'
import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { User, TokenResponse } from '@/types'

interface AuthState {
  user: User | null
  token: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (userData: any) => Promise<User>
  logout: () => void
  refreshAccessToken: () => Promise<boolean>
  setUser: (user: User) => void
}

// Create axios instance
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
})

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      refreshToken: null,
      isAuthenticated: false,

      login: async (email: string, password: string) => {
        try {
          const response = await api.post<TokenResponse>('/api/auth/login', {
            email,
            password,
          })
          
          const { access_token, refresh_token } = response.data
          
          // Set tokens in store
          set({
            token: access_token,
            refreshToken: refresh_token,
            isAuthenticated: true,
          })
          
          // Get user info
          const userResponse = await api.get<User>('/api/auth/me', {
            headers: { Authorization: `Bearer ${access_token}` },
          })
          
          set({ user: userResponse.data })
        } catch (error: any) {
          throw new Error(error.response?.data?.detail || 'Login failed')
        }
      },

      register: async (userData: any) => {
        try {
          const response = await api.post<User>('/api/auth/register', userData)
          // After registration, user needs to login
          return response.data
        } catch (error: any) {
          throw new Error(error.response?.data?.detail || 'Registration failed')
        }
      },

      logout: () => {
        set({
          user: null,
          token: null,
          refreshToken: null,
          isAuthenticated: false,
        })
      },

      refreshAccessToken: async () => {
        try {
          const { refreshToken } = get()
          if (!refreshToken) return false

          const response = await api.post<TokenResponse>('/api/auth/refresh', {
            refresh_token: refreshToken,
          })

          const { access_token, refresh_token } = response.data
          
          set({
            token: access_token,
            refreshToken: refresh_token,
          })

          return true
        } catch (error) {
          // If refresh fails, logout
          get().logout()
          return false
        }
      },

      setUser: (user: User) => {
        set({ user })
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        token: state.token,
        refreshToken: state.refreshToken,
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)

// Request interceptor to add auth header
api.interceptors.request.use((config) => {
  const { token } = useAuthStore.getState()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      const success = await useAuthStore.getState().refreshAccessToken()
      if (success) {
        const { token } = useAuthStore.getState()
        originalRequest.headers.Authorization = `Bearer ${token}`
        return api(originalRequest)
      }
    }

    return Promise.reject(error)
  }
)
