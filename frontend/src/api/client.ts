import axios from 'axios'

export const TOKEN_KEY = 'twiggy_access_token'

const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_BASE_URL ||
    'http://127.0.0.1:8000',

  timeout: 120000,

  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem(TOKEN_KEY)

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

api.interceptors.response.use(
  (response) => response,

  (error) => {
    if (error.response?.status === 401) {
      const hadToken = sessionStorage.getItem(TOKEN_KEY)

      sessionStorage.removeItem(TOKEN_KEY)

      if (hadToken) {
        window.dispatchEvent(
          new Event('twiggy:unauthorized')
        )
      }
    }

    return Promise.reject(error)
  }
)

export default api