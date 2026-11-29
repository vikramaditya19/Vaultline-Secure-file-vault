/**
 * A short, comparable form of a public key. Two people read it to each other
 * over a channel the server does not control to confirm that the key used for
 * sharing is really theirs.
 */
import { base64ToBuffer } from './cryptoUtils'

/** First 128 bits of SHA-256 over the SPKI bytes, as eight groups of four hex digits. */
export async function fingerprintPublicKey(publicKeyB64) {
  const digest = await crypto.subtle.digest('SHA-256', base64ToBuffer(publicKeyB64))
  const hex = [...new Uint8Array(digest, 0, 16)].map((byte) => byte.toString(16).padStart(2, '0')).join('')
  return hex.match(/.{4}/g).join(' ')
}
