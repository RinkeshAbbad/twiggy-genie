import { create } from 'zustand'
import { authService } from '@/features/auth/services/authService'
import type {
  User,
  LoginRequest,
  SignupRequest,
  RegisterRequest,
  OnboardingRequest,
} from '@/types/auth'

interface AuthState {
  user: User | null
  loading: boolean
  initialized: boolean

  initialize: () => Promise<void>
  login: (payload: LoginRequest) => Promise<void>
  signup: (payload: SignupRequest) => Promise<void>
  register: (payload: RegisterRequest) => Promise<void>
  completeOnboarding: (payload: OnboardingRequest) => Promise<void>
  refreshProfile: () => Promise<void>
  logout: () => void
}

export const useAuthStore = create<AuthState>(
  (set, get) => ({
    user: null,
    loading: false,
    initialized: false,

    initialize: async () => {
      if (get().initialized || get().loading) return

      const token = sessionStorage.getItem(
        'twiggy_token'
      )

      if (!token) {
        set({ initialized: true })
        return
      }

      set({ loading: true })

      try {
        const user = await authService.getProfile()
        set({ user })
      } catch {
        sessionStorage.removeItem('twiggy_token')
        set({ user: null })
      } finally {
        set({
          loading: false,
          initialized: true,
        })
      }
    },

    login: async payload => {
      set({ loading: true })

      try {
        const result = await authService.login(payload)

        sessionStorage.setItem(
          'twiggy_token',
          result.token
        )

        const user = await authService.getProfile()

        set({ user, initialized: true })
      } catch (error) {
        sessionStorage.removeItem('twiggy_token')
        set({ user: null })
        throw error
      } finally {
        set({ loading: false })
      }
    },

    signup: async payload => {
      set({ loading: true })

      try {
        const result = await authService.signup(payload)

        sessionStorage.setItem(
          'twiggy_token',
          result.token
        )

        const user = await authService.getProfile()

        set({ user, initialized: true })
      } catch (error) {
        sessionStorage.removeItem('twiggy_token')
        set({ user: null })
        throw error
      } finally {
        set({ loading: false })
      }
    },

    register: async payload => {
      set({ loading: true })

      try {
        const result = await authService.register(payload)

        sessionStorage.setItem(
          'twiggy_token', result.token
        )

        const user = await authService.getProfile()

        set({ user, initialized: true })
      } catch (error) {
        sessionStorage.removeItem('twiggy_token')
        set({ user: null })
        throw error
      } finally {
        set({ loading: false })
      }
    },

    completeOnboarding: async payload => {
      set({ loading: true })

      try {
        const user = await authService.completeOnboarding(payload)
        set({ user })
      } finally {
        set({ loading: false })
      }
    },

    refreshProfile: async () => {
      const user = await authService.getProfile()
      set({ user })
    },

    logout: () => {
      sessionStorage.removeItem('twiggy_token')

      set({
        user: null,
        loading: false,
        initialized: true,
      })
    },
  })
)
