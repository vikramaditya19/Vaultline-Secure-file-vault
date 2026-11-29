import { describe, expect, it } from 'vitest'
import {
  generateSalt,
  generateIv,
  packIvAndData,
  unpackIvAndData,
  bufferToBase64,
  base64ToBuffer,
  stringToBytes,
  bytesToString,
} from './cryptoUtils'

describe('cryptoUtils Comprehensive Test Suite', () => {
  describe('CSPRNG Entropy Generators', () => {
    it('generates a 16-byte cryptographically secure salt', () => {
      const salt1 = generateSalt()
      const salt2 = generateSalt()
      expect(salt1).toBeInstanceOf(Uint8Array)
      expect(salt1.byteLength).toBe(16)
      expect(salt2.byteLength).toBe(16)
      // High-entropy randomness check: consecutive salts must never collide
      expect(salt1).not.toEqual(salt2)
    })

    it('generates a 12-byte initialization vector (IV) for AES-GCM', () => {
      const iv1 = generateIv()
      const iv2 = generateIv()
      expect(iv1).toBeInstanceOf(Uint8Array)
      expect(iv1.byteLength).toBe(12)
      expect(iv2.byteLength).toBe(12)
      expect(iv1).not.toEqual(iv2)
    })
  })

  describe('IV and Payload Packing Protocols', () => {
    it('packs 12-byte IV with payload into a contiguous ArrayBuffer', () => {
      const iv = new Uint8Array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
      const data = new Uint8Array([100, 101, 102, 103, 104])
      const packed = packIvAndData(iv, data.buffer)

      expect(packed).toBeInstanceOf(ArrayBuffer)
      expect(packed.byteLength).toBe(12 + 5)

      const packedBytes = new Uint8Array(packed)
      expect(packedBytes.slice(0, 12)).toEqual(iv)
      expect(packedBytes.slice(12)).toEqual(data)
    })

    it('unpacks contiguous ArrayBuffer back into IV and distinct ciphertext data', () => {
      const iv = generateIv()
      const samplePayload = new Uint8Array([20, 21, 22, 23, 24, 25, 26, 27])
      const packed = packIvAndData(iv, samplePayload.buffer)

      const unpacked = unpackIvAndData(packed)
      expect(unpacked.iv).toBeInstanceOf(Uint8Array)
      expect(unpacked.iv.byteLength).toBe(12)
      expect(unpacked.iv).toEqual(iv)

      expect(unpacked.data).toBeInstanceOf(ArrayBuffer)
      expect(new Uint8Array(unpacked.data)).toEqual(samplePayload)
    })

    it('throws when attempting to unpack buffer smaller than 12-byte IV header', () => {
      const tooShort = new Uint8Array([1, 2, 3, 4, 5]).buffer
      expect(() => unpackIvAndData(tooShort)).toThrow()
    })
  })

  describe('Base64 and Binary Serialization', () => {
    it('accurately converts ArrayBuffer to Base64 and reverses back', () => {
      const originalBytes = new Uint8Array([0, 1, 127, 128, 254, 255, 65, 66, 67])
      const base64Str = bufferToBase64(originalBytes.buffer)

      expect(typeof base64Str).toBe('string')
      expect(base64Str.length).toBeGreaterThan(0)

      const recoveredBuffer = base64ToBuffer(base64Str)
      expect(new Uint8Array(recoveredBuffer)).toEqual(originalBytes)
    })

    it('handles empty buffer Base64 roundtrip', () => {
      const empty = new Uint8Array(0).buffer
      const b64 = bufferToBase64(empty)
      expect(b64).toBe('')
      const recovered = base64ToBuffer(b64)
      expect(recovered.byteLength).toBe(0)
    })

    it('converts UTF-8 strings to Uint8Array bytes and recovers without data loss', () => {
      const testString = 'Vaultline Zero-Knowledge Client Cryptography 🔒 2026'
      const bytes = stringToBytes(testString)
      expect(bytes).toBeInstanceOf(Uint8Array)
      expect(bytes.byteLength).toBeGreaterThan(0)

      const recoveredString = bytesToString(bytes)
      expect(recoveredString).toBe(testString)
    })
  })
})
