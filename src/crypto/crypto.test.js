import { describe, expect, it } from 'vitest'
import { deriveAuthAndWrapKeys } from './passwordAuth'
import { generateSalt } from './cryptoUtils'
import { generateUserKeyPair, wrapPrivateKey, unwrapPrivateKey, openKeyPair, exportPublicKey } from './keyManagement'
import { generateFileKey, wrapFileKey, unwrapFileKey } from './fileCrypto'

describe('Vaultline key derivation', () => {
  it('reproduces the authentication proof with the same password and salt', async () => {
    const salt = generateSalt()
    const first = await deriveAuthAndWrapKeys('A classroom-beating password 42', salt)
    const second = await deriveAuthAndWrapKeys('A classroom-beating password 42', salt)
    expect(second.authProofB64).toBe(first.authProofB64)
  })

  it('can wrap and recover a private key', async () => {
    const { wrapKey } = await deriveAuthAndWrapKeys('Another excellent password 7', generateSalt())
    const pair = await generateUserKeyPair()
    const wrapped = await wrapPrivateKey(pair.privateKey, wrapKey)
    const recovered = await unwrapPrivateKey(wrapped, wrapKey)
    expect(recovered.type).toBe('private')
    expect(recovered.algorithm.name).toBe('RSA-OAEP')
  })

  it('rebuilds the owner public key locally and locks the private key in', async () => {
    const { wrapKey } = await deriveAuthAndWrapKeys('Yet another fine password 9', generateSalt())
    const pair = await generateUserKeyPair()
    const opened = await openKeyPair(await wrapPrivateKey(pair.privateKey, wrapKey), wrapKey)

    expect(await exportPublicKey(opened.publicKey)).toBe(await exportPublicKey(pair.publicKey))
    expect(opened.privateKey.extractable).toBe(false)

    const dek = await generateFileKey()
    const recovered = await unwrapFileKey(await wrapFileKey(dek, opened.publicKey), opened.privateKey)
    expect(await crypto.subtle.exportKey('raw', recovered)).toEqual(await crypto.subtle.exportKey('raw', dek))
  })
})
