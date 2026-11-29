import { describe, expect, it } from 'vitest'
import { reencryptFile } from './rotation'
import { decryptFileContent, decryptToFile, encryptFile, generateFileKey, unwrapFileKey, wrapFileKey } from './fileCrypto'
import { exportPublicKey, generateUserKeyPair } from './keyManagement'

describe('file key rotation', () => {
  it('gives remaining readers the new key and leaves the old key useless', async () => {
    const [owner, friend] = await Promise.all([generateUserKeyPair(), generateUserKeyPair()])
    const oldKey = await generateFileKey()
    const original = await encryptFile(new File(['quarterly numbers'], 'q3.txt', { type: 'text/plain' }), oldKey)

    const rotated = await reencryptFile({
      ciphertext: original.ciphertext,
      encryptedMetadataB64: original.encryptedMetadataB64,
      wrappedKeyB64: await wrapFileKey(oldKey, owner.publicKey),
      privateKey: owner.privateKey,
      ownerPublicKey: owner.publicKey,
      recipients: [{ email: 'friend@example.com', publicKeyB64: await exportPublicKey(friend.publicKey) }],
    })

    for (const [wrappedKey, privateKey] of [
      [rotated.wrappedKeyB64, owner.privateKey],
      [rotated.recipients[0].wrappedKey, friend.privateKey],
    ]) {
      const key = await unwrapFileKey(wrappedKey, privateKey)
      const { file } = await decryptToFile(rotated.ciphertext, rotated.encryptedMetadataB64, key)
      expect(file.name).toBe('q3.txt')
      expect(await file.text()).toBe('quarterly numbers')
    }
    await expect(decryptFileContent(rotated.ciphertext, oldKey)).rejects.toThrow()
  })
})
