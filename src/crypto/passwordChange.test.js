import { describe, expect, it } from 'vitest'
import { rewrapForNewPassword } from './passwordChange'
import { deriveAuthAndWrapKeys } from './passwordAuth'
import { generateUserKeyPair, wrapPrivateKey, openKeyPair, exportPublicKey } from './keyManagement'
import { base64ToBuffer, bufferToBase64, generateSalt } from './cryptoUtils'

async function account(password) {
  const salt = generateSalt()
  const { wrapKey } = await deriveAuthAndWrapKeys(password, salt)
  const pair = await generateUserKeyPair()
  return {
    pair,
    currentSaltB64: bufferToBase64(salt),
    wrappedPrivateKeyB64: await wrapPrivateKey(pair.privateKey, wrapKey),
  }
}

describe('password change', () => {
  it('keeps the same keypair, readable only with the new password', async () => {
    const before = await account('Original passphrase 11')
    const change = await rewrapForNewPassword({
      ...before,
      currentPassword: 'Original passphrase 11',
      newPassword: 'Replacement passphrase 22',
    })

    expect(change.newSaltB64).not.toBe(before.currentSaltB64)
    expect(change.newAuthProofB64).not.toBe(change.currentAuthProofB64)

    const salt = base64ToBuffer(change.newSaltB64)
    const fresh = await deriveAuthAndWrapKeys('Replacement passphrase 22', salt)
    const opened = await openKeyPair(change.newWrappedPrivateKeyB64, fresh.wrapKey)
    expect(await exportPublicKey(opened.publicKey)).toBe(await exportPublicKey(before.pair.publicKey))

    const stale = await deriveAuthAndWrapKeys('Original passphrase 11', salt)
    await expect(openKeyPair(change.newWrappedPrivateKeyB64, stale.wrapKey)).rejects.toThrow()
  })

  it('refuses a wrong current password', async () => {
    const before = await account('Original passphrase 11')
    await expect(
      rewrapForNewPassword({ ...before, currentPassword: 'Not the passphrase 33', newPassword: 'Replacement 44 ok' })
    ).rejects.toThrow('Current password is incorrect.')
  })
})
