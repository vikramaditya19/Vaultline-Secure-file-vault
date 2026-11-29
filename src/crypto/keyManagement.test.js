import { describe, expect, it } from 'vitest'
import {
  generateUserKeyPair,
  exportPublicKey,
  importPublicKey,
  wrapPrivateKey,
  unwrapPrivateKey,
} from './keyManagement'
import { deriveAuthAndWrapKeys } from './passwordAuth'
import { generateSalt } from './cryptoUtils'

describe('keyManagement Subsystem & Key Lifecycle', () => {
  it('generates a 3072-bit RSA-OAEP public/private keypair', async () => {
    const pair = await generateUserKeyPair()
    expect(pair).toBeDefined()
    expect(pair.publicKey).toBeDefined()
    expect(pair.privateKey).toBeDefined()

    expect(pair.publicKey.algorithm.name).toBe('RSA-OAEP')
    expect(pair.publicKey.algorithm.modulusLength).toBe(3072)
    expect(pair.publicKey.type).toBe('public')

    expect(pair.privateKey.algorithm.name).toBe('RSA-OAEP')
    expect(pair.privateKey.algorithm.modulusLength).toBe(3072)
    expect(pair.privateKey.type).toBe('private')
  })

  it('exports public key as SPKI Base64 and re-imports successfully', async () => {
    const pair = await generateUserKeyPair()
    const spkiB64 = await exportPublicKey(pair.publicKey)

    expect(typeof spkiB64).toBe('string')
    expect(spkiB64.length).toBeGreaterThan(100)

    const reimported = await importPublicKey(spkiB64)
    expect(reimported.type).toBe('public')
    expect(reimported.algorithm.name).toBe('RSA-OAEP')
    expect(reimported.algorithm.modulusLength).toBe(3072)
  })

  it('wraps private key with AES-GCM wrapKey and recovers functional private key', async () => {
    const { wrapKey } = await deriveAuthAndWrapKeys('UserSecretMasterPassword123!', generateSalt())
    const pair = await generateUserKeyPair()

    const wrappedB64 = await wrapPrivateKey(pair.privateKey, wrapKey)
    expect(typeof wrappedB64).toBe('string')
    expect(wrappedB64.length).toBeGreaterThan(500)

    const recoveredPrivateKey = await unwrapPrivateKey(wrappedB64, wrapKey)
    expect(recoveredPrivateKey.type).toBe('private')
    expect(recoveredPrivateKey.algorithm.name).toBe('RSA-OAEP')
    expect(recoveredPrivateKey.usages).toContain('unwrapKey')
  })

  it('fails to unwrap private key when wrong wrapKey is provided', async () => {
    const salt = generateSalt()
    const { wrapKey: correctKey } = await deriveAuthAndWrapKeys('PasswordAlpha1', salt)
    const { wrapKey: wrongKey } = await deriveAuthAndWrapKeys('PasswordBeta2', salt)

    const pair = await generateUserKeyPair()
    const wrappedB64 = await wrapPrivateKey(pair.privateKey, correctKey)

    await expect(unwrapPrivateKey(wrappedB64, wrongKey)).rejects.toThrow()
  })

  it('fails to unwrap private key when ciphertext is corrupted or truncated', async () => {
    const { wrapKey } = await deriveAuthAndWrapKeys('CorrectPassword1', generateSalt())
    const pair = await generateUserKeyPair()
    const wrappedB64 = await wrapPrivateKey(pair.privateKey, wrapKey)

    // Truncate Base64 payload
    const corruptedB64 = wrappedB64.substring(0, wrappedB64.length - 20)
    await expect(unwrapPrivateKey(corruptedB64, wrapKey)).rejects.toThrow()
  })
})
