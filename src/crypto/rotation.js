/**
 * Re-encrypts a file under a fresh key, so that a key someone already holds is
 * useless against the new ciphertext. Runs entirely in the owner's browser.
 */
import { decryptFileContent, decryptFileMetadata, encryptFile, generateFileKey, unwrapFileKey, wrapFileKey } from './fileCrypto'
import { importPublicKey } from './keyManagement'

export async function reencryptFile({
  ciphertext,
  encryptedMetadataB64,
  wrappedKeyB64,
  privateKey,
  ownerPublicKey,
  recipients,
}) {
  const oldKey = await unwrapFileKey(wrappedKeyB64, privateKey)
  const [metadata, plaintext] = await Promise.all([
    decryptFileMetadata(encryptedMetadataB64, oldKey),
    decryptFileContent(ciphertext, oldKey),
  ])

  const newKey = await generateFileKey()
  const encrypted = await encryptFile(new File([plaintext], metadata.filename, { type: metadata.mimeType }), newKey)

  return {
    ciphertext: encrypted.ciphertext,
    encryptedMetadataB64: encrypted.encryptedMetadataB64,
    wrappedKeyB64: await wrapFileKey(newKey, ownerPublicKey),
    recipients: await Promise.all(
      recipients.map(async ({ email, publicKeyB64 }) => ({
        email,
        wrappedKey: await wrapFileKey(newKey, await importPublicKey(publicKeyB64)),
      }))
    ),
  }
}
