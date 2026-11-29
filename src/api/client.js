/**
 * Shared Axios client for the real FastAPI boundary.
 *
 * Axios selects Content-Type per payload: JSON for ordinary API calls and
 * multipart/form-data (including its generated boundary) for encrypted files.
 */
import axios from 'axios'

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
})

let authTokenGetter = () => null

/** Called from AuthContext so requests can attach the current JWT. */
export function registerAuthTokenGetter(getter) {
  authTokenGetter = getter
}

let unauthorizedHandler = () => {}

/** Called from AuthContext so an expired or revoked token locks the vault. */
export function registerUnauthorizedHandler(handler) {
  unauthorizedHandler = handler
}

apiClient.interceptors.request.use((config) => {
  const token = authTokenGetter()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // A 401 on a request that carried the current token means the session is
    // over. A 401 without one is just a failed sign-in.
    const token = authTokenGetter()
    if (error.response?.status === 401 && token && error.config?.headers?.Authorization === `Bearer ${token}`) {
      unauthorizedHandler()
    }
    const normalized = {
      status: error.response?.status ?? null,
      message: error.response?.data?.detail || error.response?.data?.message || error.message || 'Request failed',
      original: error,
    }
    return Promise.reject(normalized)
  }
)
