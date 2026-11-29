import { afterEach, describe, expect, it, vi } from 'vitest'
import { apiClient, registerAuthTokenGetter, registerUnauthorizedHandler } from './client'

function failWith(status) {
  return async (config) => {
    throw Object.assign(new Error('request failed'), { config, response: { status, data: {} } })
  }
}

describe('expired session handling', () => {
  const originalAdapter = apiClient.defaults.adapter

  afterEach(() => {
    apiClient.defaults.adapter = originalAdapter
    registerAuthTokenGetter(() => null)
    registerUnauthorizedHandler(() => {})
  })

  it('locks the vault when an authenticated request gets a 401', async () => {
    const lock = vi.fn()
    registerAuthTokenGetter(() => 'expired-token')
    registerUnauthorizedHandler(lock)
    apiClient.defaults.adapter = failWith(401)

    await expect(apiClient.get('/files')).rejects.toMatchObject({ status: 401 })
    expect(lock).toHaveBeenCalledOnce()
  })

  it('leaves a failed sign-in alone', async () => {
    const lock = vi.fn()
    registerUnauthorizedHandler(lock)
    apiClient.defaults.adapter = failWith(401)

    await expect(apiClient.post('/auth/login', {})).rejects.toMatchObject({ status: 401 })
    expect(lock).not.toHaveBeenCalled()
  })
})
