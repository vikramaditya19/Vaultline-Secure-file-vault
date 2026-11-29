import { describe, expect, it } from 'vitest'
import { deriveAuthAndWrapKeys } from './passwordAuth'
import { generateSalt } from './cryptoUtils'
import { generateUserKeyPair, wrapPrivateKey, unwrapPrivateKey, openKeyPair, exportPublicKey } from './keyManagement'
import {
  generateFileKey,
  encryptFile,
  decryptFileContent,
  decryptFileMetadata,
  wrapFileKey,
  unwrapFileKey,
} from './fileCrypto'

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

describe('Vaultline Envelope Encryption & Sharing', () => {
  it('generates a valid AES-256-GCM file key (DEK)', async () => {
    const dek = await generateFileKey()
    expect(dek.type).toBe('secret')
    expect(dek.algorithm.name).toBe('AES-GCM')
    expect(dek.algorithm.length).toBe(256)
  })

  it('encrypts and recovers file content and metadata accurately', async () => {
    const dek = await generateFileKey()
    const rawPayload = 'Secret Vaultline zero-knowledge text contents'
    const blob = new Blob([rawPayload], { type: 'text/plain' })
    const file = new File([blob], 'secret-document.txt', { type: 'text/plain' })

    const encrypted = await encryptFile(file, dek)
    expect(encrypted.ciphertext).toBeInstanceOf(ArrayBuffer)
    expect(typeof encrypted.encryptedMetadataB64).toBe('string')

    const decryptedContent = await decryptFileContent(encrypted.ciphertext, dek)
    const decryptedText = new TextDecoder().decode(decryptedContent)
    expect(decryptedText).toBe(rawPayload)

    const metadata = await decryptFileMetadata(encrypted.encryptedMetadataB64, dek)
    expect(metadata.filename).toBe('secret-document.txt')
    expect(metadata.mimeType).toBe('text/plain')
  })

  it('allows multi-recipient sharing via DEK re-wrapping without re-encrypting file payload', async () => {
    // Generate keys for Alice (Owner) and Bob (Recipient)
    const aliceKeys = await generateUserKeyPair()
    const bobKeys = await generateUserKeyPair()

    // Alice creates a file and encrypts it with a DEK
    const dek = await generateFileKey()
    const originalText = 'Confidential financial projections 2026'
    const file = new File([originalText], 'finances.txt', { type: 'text/plain' })
    const encrypted = await encryptFile(file, dek)

    // Alice wraps DEK with her public key
    const aliceWrappedDek = await wrapFileKey(dek, aliceKeys.publicKey)

    // Later, Alice shares the file with Bob:
    // 1. Alice unwraps DEK using her private key
    const recoveredDek = await unwrapFileKey(aliceWrappedDek, aliceKeys.privateKey)

    // 2. Alice wraps that same DEK with Bob's public key
    const bobWrappedDek = await wrapFileKey(recoveredDek, bobKeys.publicKey)

    // 3. Bob receives ciphertext and unwraps DEK with his own private key
    const bobUnwrappedDek = await unwrapFileKey(bobWrappedDek, bobKeys.privateKey)

    // 4. Bob decrypts the original ciphertext successfully
    const bobDecryptedContent = await decryptFileContent(encrypted.ciphertext, bobUnwrappedDek)
    const bobDecryptedText = new TextDecoder().decode(bobDecryptedContent)
    expect(bobDecryptedText).toBe(originalText)
  })

  it('rejects tampered ciphertext during GCM authentication verification', async () => {
    const dek = await generateFileKey()
    const file = new File(['Authentic untouched data'], 'auth.txt', { type: 'text/plain' })
    const encrypted = await encryptFile(file, dek)

    // Tamper with ciphertext by flipping bytes
    const tamperedCiphertext = new Uint8Array(encrypted.ciphertext.slice(0))
    tamperedCiphertext[tamperedCiphertext.length - 1] ^= 0xff

    await expect(
      decryptFileContent(tamperedCiphertext.buffer, dek)
    ).rejects.toThrow()
  })
})
