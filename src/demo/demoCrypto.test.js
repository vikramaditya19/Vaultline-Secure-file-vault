import { describe, expect, it } from 'vitest'
import { generateUserKeyPair } from '../crypto/keyManagement'
import { deriveDemoKeys, encryptDemoFile, encryptSample, openDemoFile, shareDemoFile } from './demoCrypto'

const sample = () => new File(['Quarterly plan: ship the vault.'], 'plan.txt', { type: 'text/plain' })

describe('demo operations', () => {
  it('derives a real proof that changes with the salt, and a locked wrap key', async () => {
    const first = await deriveDemoKeys('A long demo password 42')
    const second = await deriveDemoKeys('A long demo password 42')

    expect(first.authProofB64).toHaveLength(44)
    expect(first.authProofB64).not.toBe(second.authProofB64)
    expect(first.wrapKeyExtractable).toBe(false)
  })

  it('encrypts a landing page sample without leaving the text readable', async () => {
    const { publicKey } = await generateUserKeyPair()
    const sample = await encryptSample('notes.txt', 'Quarterly plan', publicKey)

    expect(sample.keyHex).toMatch(/^[0-9a-f]{32}$/)
    expect(sample.cipherHex.split(' ')).toHaveLength(32)
    expect(sample.wrappedKeyB64).toHaveLength(512)
    expect(sample.storageName).toMatch(/\.enc$/)
  })

  it('encrypts, shares and opens a file', async () => {
    const vault = await encryptDemoFile(sample())
    expect(new TextDecoder().decode(vault.ciphertext)).not.toContain('Quarterly plan')

    const share = await shareDemoFile(vault)
    expect(share.filenameSeenByRecipient).toBe('plan.txt')
    expect(share.wrappedKeyB64).not.toBe(vault.wrappedKeyB64)

    expect(await openDemoFile(vault)).toEqual({ ok: true, preview: 'Quarterly plan: ship the vault.' })
  })

  it('rejects a flipped bit without damaging the stored copy', async () => {
    const vault = await encryptDemoFile(sample())

    expect(await openDemoFile(vault, { tamper: true })).toEqual({ ok: false, errorName: 'OperationError' })
    expect((await openDemoFile(vault)).ok).toBe(true)
  })
})
