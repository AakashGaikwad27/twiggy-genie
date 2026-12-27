import api from './client'

import type {
  LoginRequest,
  RegisterRequest,
  TokenResponse,
  User,
} from '../types'

export const authApi = {
  async login(data: LoginRequest) {
    const response = await api.post<TokenResponse>(
      '/api/auth/login',
      data
    )

    return response.data
  },

  async register(data: RegisterRequest) {
    const response = await api.post<TokenResponse>(
      '/api/auth/register',
      data
    )

    return response.data
  },

  async getProfile() {
    const response = await api.get<User>(
      '/api/auth/me'
    )

    return response.data
  },

  async updateProfile(
    data: Partial<Omit<User, 'id' | 'email'>>
  ) {
    const response = await api.patch<User>(
      '/api/auth/me',
      data
    )

    return response.data
  },
}