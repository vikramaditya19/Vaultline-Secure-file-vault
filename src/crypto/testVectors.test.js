import { describe, expect, it } from 'vitest'
import { AES_256_GCM_TEST_VECTORS, hexToBytes, bytesToHex } from './vectors/aesGcmVectors'
import { HKDF_SHA256_TEST_VECTORS } from './vectors/hkdfVectors'
import { PBKDF2_SHA256_TEST_VECTORS } from './vectors/pbkdf2Vectors'

describe('Cryptographic Standards Known Answer Tests (KAT)', () => {
  describe('NIST SP 800-38D AES-256-GCM CAVP Vector Verification', () => {
    AES_256_GCM_TEST_VECTORS.forEach((vector) => {
      it(`verifies NIST vector: ${vector.id} (${vector.description})`, async () => {
        const keyBytes = hexToBytes(vector.keyHex)
        const ivBytes = hexToBytes(vector.ivHex)
        const plaintextBytes = hexToBytes(vector.plaintextHex)
        const aadBytes = hexToBytes(vector.aadHex)

        // Import raw AES key
        const cryptoKey = await crypto.subtle.importKey(
          'raw',
          keyBytes,
          { name: 'AES-GCM' },
          false,
          ['encrypt', 'decrypt']
        )

        // Encrypt with Web Crypto API
        const encryptedBuffer = await crypto.subtle.encrypt(
          {
            name: 'AES-GCM',
            iv: ivBytes,
            additionalData: aadBytes.byteLength > 0 ? aadBytes : undefined,
            tagLength: 128,
          },
          cryptoKey,
          plaintextBytes
        )

        const encryptedBytes = new Uint8Array(encryptedBuffer)
        // In Web Crypto AES-GCM, the 16-byte authentication tag is appended to the ciphertext
        const ciphertextLength = plaintextBytes.byteLength
        const actualCiphertextBytes = encryptedBytes.slice(0, ciphertextLength)
        const actualTagBytes = encryptedBytes.slice(ciphertextLength)

        if (vector.ciphertextHex) {
          expect(bytesToHex(actualCiphertextBytes)).toBe(vector.ciphertextHex)
        }
        if (vector.tagHex) {
          expect(bytesToHex(actualTagBytes)).toBe(vector.tagHex)
        }

        // Test Decryption
        const decryptedBuffer = await crypto.subtle.decrypt(
          {
            name: 'AES-GCM',
            iv: ivBytes,
            additionalData: aadBytes.byteLength > 0 ? aadBytes : undefined,
            tagLength: 128,
          },
          cryptoKey,
          encryptedBuffer
        )

        expect(bytesToHex(new Uint8Array(decryptedBuffer))).toBe(vector.plaintextHex)
      })
    })
  })

  describe('RFC 5869 HKDF-SHA256 Vector Verification', () => {
    HKDF_SHA256_TEST_VECTORS.slice(0, 3).forEach((vector) => {
      it(`verifies HKDF vector: ${vector.id} (${vector.description})`, async () => {
        const ikmBytes = hexToBytes(vector.ikmHex)
        const saltBytes = hexToBytes(vector.saltHex)
        const infoBytes = hexToBytes(vector.infoHex)

        // Web Crypto HKDF import
        const baseKey = await crypto.subtle.importKey(
          'raw',
          ikmBytes,
          { name: 'HKDF' },
          false,
          ['deriveBits']
        )

        // Derive bits
        const derivedBits = await crypto.subtle.deriveBits(
          {
            name: 'HKDF',
            hash: 'SHA-256',
            salt: saltBytes,
            info: infoBytes,
          },
          baseKey,
          vector.length * 8
        )

        const actualOkmHex = bytesToHex(new Uint8Array(derivedBits))
        expect(actualOkmHex).toBe(vector.okmHex)
      })
    })
  })

  describe('RFC 6070 PBKDF2-HMAC-SHA256 Vector Verification', () => {
    PBKDF2_SHA256_TEST_VECTORS.slice(0, 3).forEach((vector) => {
      it(`verifies PBKDF2 vector: ${vector.id} (${vector.iterations} iterations)`, async () => {
        const saltBytes = hexToBytes(vector.saltHex)
        const passwordBytes = new TextEncoder().encode(vector.password)

        const baseKey = await crypto.subtle.importKey(
          'raw',
          passwordBytes,
          { name: 'PBKDF2' },
          false,
          ['deriveBits']
        )

        const derivedBits = await crypto.subtle.deriveBits(
          {
            name: 'PBKDF2',
            hash: 'SHA-256',
            salt: saltBytes,
            iterations: vector.iterations,
          },
          baseKey,
          vector.keyLengthBytes * 8
        )

        const actualHex = bytesToHex(new Uint8Array(derivedBits))
        expect(actualHex).toBe(vector.expectedDerivedKeyHex)
      })
    })
  })
})
