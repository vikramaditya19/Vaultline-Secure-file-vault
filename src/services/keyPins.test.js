import { describe, expect, it } from 'vitest'
import { checkPin, savePin } from './keyPins'
import { fingerprintPublicKey } from '../crypto/fingerprint'
import { generateUserKeyPair, exportPublicKey } from '../crypto/keyManagement'

function memoryStorage() {
  const items = new Map()
  return { getItem: (key) => items.get(key) ?? null, setItem: (key, value) => items.set(key, value) }
}

describe('recipient key pinning', () => {
  it('gives each key a stable, distinct fingerprint', async () => {
    const [first, second] = await Promise.all([generateUserKeyPair(), generateUserKeyPair()])
    const firstKey = await exportPublicKey(first.publicKey)
    const print = await fingerprintPublicKey(firstKey)

    expect(print).toMatch(/^([0-9a-f]{4} ){7}[0-9a-f]{4}$/)
    expect(await fingerprintPublicKey(firstKey)).toBe(print)
    expect(await fingerprintPublicKey(await exportPublicKey(second.publicKey))).not.toBe(print)
  })

  it('flags a key that differs from the one seen before', () => {
    const storage = memoryStorage()
    expect(checkPin('owner', 'friend@example.com', 'aaaa', storage)).toBe('new')
    savePin('owner', 'friend@example.com', 'aaaa', storage)
    expect(checkPin('owner', ' Friend@Example.com ', 'aaaa', storage)).toBe('match')
    expect(checkPin('owner', 'friend@example.com', 'bbbb', storage)).toBe('changed')
    expect(checkPin('someone-else', 'friend@example.com', 'bbbb', storage)).toBe('new')
  })

  it('treats unusable storage as first use instead of failing', () => {
    const broken = {
      getItem() { throw new Error('blocked') },
      setItem() { throw new Error('blocked') },
    }
    expect(() => savePin('owner', 'friend@example.com', 'aaaa', broken)).not.toThrow()
    expect(checkPin('owner', 'friend@example.com', 'aaaa', broken)).toBe('new')
  })
})
