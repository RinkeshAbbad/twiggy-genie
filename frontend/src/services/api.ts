import axios from 'axios'
import { env } from '@/config/env'

export const api = axios.create({
  baseURL: env.apiBaseUrl,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('twiggy_token')

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      sessionStorage.removeItem('twiggy_token')
      window.dispatchEvent(
        new Event('twiggy:unauthorized')
      )
    }

    return Promise.reject(error)
  }
)

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail

    if (typeof detail === 'string') {
      return detail
    }

    if (Array.isArray(detail)) {
      return detail
        .map(item => item.msg || 'Invalid input')
        .join('. ')
    }

    if (!error.response) {
      return 'Unable to connect to Twiggy. Please try again.'
    }
  }

  return 'Something went wrong. Please try again.'
}
