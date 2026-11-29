/**
 * The operations behind the /demo page. They call the same crypto modules the
 * vault uses, and nothing here talks to a server.
 */
import { bufferToBase64, bytesToString, generateSalt } from '../crypto/cryptoUtils'
import { deriveAuthAndWrapKeys } from '../crypto/passwordAuth'
import { exportPublicKey, generateUserKeyPair } from '../crypto/keyManagement'
import { fingerprintPublicKey } from '../crypto/fingerprint'
import {
  decryptFileContent,
  decryptFileMetadata,
  encryptFile,
  generateFileKey,
  unwrapFileKey,
  wrapFileKey,
} from '../crypto/fileCrypto'

const PREVIEW_BYTES = 200

/** Derives the login proof and the wrap key from a password and a fresh salt. */
export async function deriveDemoKeys(password, iterations) {
  const salt = generateSalt()
  const { authProofB64, wrapKey } = await deriveAuthAndWrapKeys(password, salt, { iterations })
  return { saltB64: bufferToBase64(salt), authProofB64, wrapKeyExtractable: wrapKey.extractable }
}

/** The first bytes of a buffer as spaced hex, for showing on screen. */
export function hexPreview(bytes, length = 32) {
  return Array.from(new Uint8Array(bytes).slice(0, length), (byte) => byte.toString(16).padStart(2, '0')).join(' ')
}

/** Encrypts a short sample text and returns what each side would hold. */
export async function encryptSample(name, text, ownerPublicKey) {
  const fileKey = await generateFileKey()
  const encrypted = await encryptFile(new File([text], name, { type: 'text/plain' }), fileKey)
  const rawKey = await crypto.subtle.exportKey('raw', fileKey)
  return {
    keyHex: hexPreview(rawKey, 16).replaceAll(' ', ''),
    cipherHex: hexPreview(encrypted.ciphertext),
    encryptedMetadataB64: encrypted.encryptedMetadataB64,
    wrappedKeyB64: await wrapFileKey(fileKey, ownerPublicKey),
    storageName: `${crypto.randomUUID()}.enc`,
  }
}

/** Encrypts a file for a new demo owner. */
export async function encryptDemoFile(file) {
  const owner = await generateUserKeyPair()
  const fileKey = await generateFileKey()
  const encrypted = await encryptFile(file, fileKey)
  return { ...encrypted, owner, wrappedKeyB64: await wrapFileKey(fileKey, owner.publicKey) }
}

/** Re-wraps the file key for a new recipient, then opens it as that recipient. */
export async function shareDemoFile(vault) {
  const recipient = await generateUserKeyPair()
  const fingerprint = await fingerprintPublicKey(await exportPublicKey(recipient.publicKey))

  const ownerKey = await unwrapFileKey(vault.wrappedKeyB64, vault.owner.privateKey)
  const wrappedKeyB64 = await wrapFileKey(ownerKey, recipient.publicKey)

  const recipientKey = await unwrapFileKey(wrappedKeyB64, recipient.privateKey)
  const { filename } = await decryptFileMetadata(vault.encryptedMetadataB64, recipientKey)

  return { fingerprint, wrappedKeyB64, filenameSeenByRecipient: filename }
}

/**
 * Decrypts the demo file. With `tamper` set, one bit of the stored ciphertext
 * is flipped first, which the authentication tag must catch.
 */
export async function openDemoFile(vault, { tamper = false } = {}) {
  const ciphertext = vault.ciphertext.slice()
  if (tamper) ciphertext[ciphertext.length - 1] ^= 1

  const fileKey = await unwrapFileKey(vault.wrappedKeyB64, vault.owner.privateKey)
  try {
    const plaintext = await decryptFileContent(ciphertext, fileKey)
    return { ok: true, preview: bytesToString(new Uint8Array(plaintext).slice(0, PREVIEW_BYTES)) }
  } catch (error) {
    return { ok: false, errorName: error.name }
  }
}
