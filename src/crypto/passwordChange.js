/**
 * Changing the password only re-encrypts the private key. The RSA keypair stays
 * the same, so no file key or file has to be touched.
 */
import { deriveAuthAndWrapKeys } from './passwordAuth'
import { unwrapPrivateKey, wrapPrivateKey } from './keyManagement'
import { base64ToBuffer, bufferToBase64, generateSalt } from './cryptoUtils'

export async function rewrapForNewPassword({ currentPassword, currentSaltB64, wrappedPrivateKeyB64, newPassword }) {
  const current = await deriveAuthAndWrapKeys(currentPassword, base64ToBuffer(currentSaltB64))

  let privateKey
  try {
    privateKey = await unwrapPrivateKey(wrappedPrivateKeyB64, current.wrapKey)
  } catch {
    throw new Error('Current password is incorrect.')
  }

  const newSalt = generateSalt()
  const next = await deriveAuthAndWrapKeys(newPassword, newSalt)

  return {
    currentAuthProofB64: current.authProofB64,
    newAuthProofB64: next.authProofB64,
    newSaltB64: bufferToBase64(newSalt),
    newWrappedPrivateKeyB64: await wrapPrivateKey(privateKey, next.wrapKey),
  }
}
