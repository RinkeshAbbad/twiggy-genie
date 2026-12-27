import { api } from '@/services/api'
import type {
  User,
  LoginRequest,
  SignupRequest,
  TokenResponse,
  RegisterRequest,
  OnboardingRequest,
} from '@/types/auth'

export const authService = {

  async register(payload: RegisterRequest) {
    const { data } = await api.post<TokenResponse>(
      '/auth/register', payload
    )
    return data
  },

  async completeOnboarding(payload: OnboardingRequest) {
    const { data } = await api.post<User>(
      '/auth/onboarding/complete', payload
    )
    return data
  },

  async login(payload: LoginRequest) {
    const { data } = await api.post<TokenResponse>(
      '/auth/login',
      payload
    )

    return data
  },

  async signup(payload: SignupRequest) {
    const { data } = await api.post<TokenResponse>(
      '/auth/signup',
      payload
    )

    return data
  },

  async getProfile() {
    const { data } = await api.get<User>(
      '/auth/me'
    )

    return data
  },

  async updateProfile(
    payload: Pick<
      User,
      'city' | 'diet' | 'allergens' |
      'budget' | 'address' | 'lat' | 'lng'
    >
  ) {
    const { data } = await api.put<User>(
      '/auth/me',
      payload
    )

    return data
  },
}
