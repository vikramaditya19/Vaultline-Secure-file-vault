import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { authService } from '../services'
import { registerAuthTokenGetter, registerUnauthorizedHandler } from '../api/client'
import { ModalContext } from './ModalContext'
import { ToastContext } from './ToastContext'
import { startIdleTimer } from '../utils/idleTimer'
import {
  deriveAuthAndWrapKeys,
  generateUserKeyPair,
  exportPublicKey,
  wrapPrivateKey,
  openKeyPair,
  base64ToBuffer,
  bufferToBase64,
  generateSalt,
} from '../crypto'
import { rewrapForNewPassword } from '../crypto/passwordChange'

export const AuthContext = createContext(null)

const IDLE_LOCK_MS = 15 * 60 * 1000

/**
 * Session shape kept in memory:
 *   user                  -> { id, email }
 *   token                 -> auth token attached to API requests
 *   privateKey            -> non-extractable CryptoKey, NEVER persisted
 *   publicKey             -> derived from the private key in this browser
 *   wrappedPrivateKeyB64  -> the encrypted private key as stored on the server
 *
 * The vault locks after 15 minutes without input.
 *
 * Deliberate tradeoff: refreshing the page loses the unwrapped private key,
 * which means the session ends and the user re-enters their password.
 * Persisting an unwrapped private key anywhere durable would mean
 * plaintext-equivalent key material sitting on disk.
 */
export function AuthProvider({ children }) {
  const [session, setSession] = useState(null)
  const [isInitializing, setIsInitializing] = useState(false)
  const { closeModal } = useContext(ModalContext)
  const { info } = useContext(ToastContext)

  const token = session?.token ?? null

  const endSession = useCallback(() => {
    closeModal()
    setSession(null)
  }, [closeModal])

  useEffect(() => {
    registerAuthTokenGetter(() => token)
  }, [token])

  useEffect(() => {
    registerUnauthorizedHandler(() => {
      endSession()
      info('Your session ended. Sign in again to unlock the vault.')
    })
  }, [endSession, info])

  const isUnlocked = Boolean(session)
  useEffect(() => {
    if (!isUnlocked) return undefined
    return startIdleTimer({
      timeoutMs: IDLE_LOCK_MS,
      onIdle: () => {
        endSession()
        info('Vault locked after 15 minutes without activity.')
      },
    })
  }, [isUnlocked, endSession, info])

  const register = useCallback(async (email, password) => {
    setIsInitializing(true)
    try {
      // Salt for a brand-new account is generated client-side and sent
      // alongside registration so login can later request it back.
      const salt = generateSalt()
      const { authProofB64, wrapKey } = await deriveAuthAndWrapKeys(password, salt)

      const keyPair = await generateUserKeyPair()
      const publicKeyB64 = await exportPublicKey(keyPair.publicKey)
      const wrappedPrivateKeyB64 = await wrapPrivateKey(keyPair.privateKey, wrapKey)

      const result = await authService.register({
        email,
        authProofB64,
        publicKeyB64,
        wrappedPrivateKeyB64,
        saltB64: bufferToBase64(salt),
      })

      const keys = await openKeyPair(wrappedPrivateKeyB64, wrapKey)
      setSession({ user: result.user, token: result.token, wrappedPrivateKeyB64, ...keys })
      return result.user
    } finally {
      setIsInitializing(false)
    }
  }, [])

  const login = useCallback(async (email, password) => {
    setIsInitializing(true)
    try {
      const { salt: saltB64 } = await authService.fetchSalt({ email })
      const salt = base64ToBuffer(saltB64)
      const { authProofB64, wrapKey } = await deriveAuthAndWrapKeys(password, salt)

      const result = await authService.login({ email, authProofB64 })
      const { wrappedPrivateKeyB64 } = result
      const keys = await openKeyPair(wrappedPrivateKeyB64, wrapKey)

      setSession({ user: result.user, token: result.token, wrappedPrivateKeyB64, ...keys })
      return result.user
    } finally {
      setIsInitializing(false)
    }
  }, [])

  const changePassword = useCallback(
    async (currentPassword, newPassword) => {
      const { salt: currentSaltB64 } = await authService.fetchSalt({ email: session.user.email })
      const change = await rewrapForNewPassword({
        currentPassword,
        currentSaltB64,
        wrappedPrivateKeyB64: session.wrappedPrivateKeyB64,
        newPassword,
      })
      const result = await authService.changePassword(change)
      // The unlocked keys are unchanged; only the token and stored envelope are new.
      setSession((current) =>
        current && { ...current, token: result.token, wrappedPrivateKeyB64: result.wrappedPrivateKeyB64 }
      )
    },
    [session]
  )

  const logout = useCallback(async () => {
    try {
      await authService.logout()
    } catch {
      // The server only acknowledges logout. Keys must be dropped even if it
      // is unreachable or the token has already expired.
    } finally {
      endSession()
    }
  }, [endSession])

  const value = useMemo(
    () => ({
      user: session?.user ?? null,
      token,
      privateKey: session?.privateKey ?? null,
      publicKey: session?.publicKey ?? null,
      isAuthenticated: Boolean(session),
      isInitializing,
      register,
      login,
      changePassword,
      logout,
    }),
    [session, token, isInitializing, register, login, changePassword, logout]
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
