import { create } from 'zustand'
import api from '@/lib/api'
import toast from 'react-hot-toast'

interface User {
  id: number
  username: string
  email: string
  first_name?: string
  last_name?: string
  role: string
}

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  login: (username_or_email: string, password: string) => Promise<void>
  register: (data: RegisterData) => Promise<void>
  logout: () => void
  fetchUser: () => Promise<void>
}

interface RegisterData {
  username: string
  email: string
  password: string
  first_name?: string
  last_name?: string
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: false,

  login: async (username_or_email: string, password: string) => {
    set({ isLoading: true })
    try {
      const response = await api.post('/auth/login', {
        username_or_email,
        password,
      })

      const { user, tokens } = response.data

      // Store tokens
      localStorage.setItem('access_token', tokens.access_token)
      localStorage.setItem('refresh_token', tokens.refresh_token)

      set({ user, isAuthenticated: true, isLoading: false })
      toast.success('Login successful!')
    } catch (error: any) {
      set({ isLoading: false })
      toast.error(error.response?.data?.detail || 'Login failed')
      throw error
    }
  },

  register: async (data: RegisterData) => {
    set({ isLoading: true })
    try {
      await api.post('/auth/register', data)
      toast.success('Registration successful! Please login.')
      set({ isLoading: false })
    } catch (error: any) {
      set({ isLoading: false })
      toast.error(error.response?.data?.detail || 'Registration failed')
      throw error
    }
  },

  logout: () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    set({ user: null, isAuthenticated: false })
    toast.success('Logged out successfully')
  },

  fetchUser: async () => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      set({ isAuthenticated: false })
      return
    }

    try {
      const response = await api.get('/auth/me')
      set({ user: response.data, isAuthenticated: true })
    } catch (error) {
      set({ user: null, isAuthenticated: false })
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
    }
  },
}))