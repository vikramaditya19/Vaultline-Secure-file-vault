/**
 * Remembers the fingerprint of each person this account has shared with, in this
 * browser only (trust on first use). If the server later returns a different key
 * for the same email, sharing stops until the user confirms it.
 *
 * Only public information is stored: email addresses and key fingerprints.
 */

const storageKey = (ownerId) => `vaultline.pins.${ownerId}`
const normalize = (email) => email.trim().toLowerCase()

function readPins(ownerId, storage) {
  try {
    return JSON.parse(storage.getItem(storageKey(ownerId))) ?? {}
  } catch {
    return {}
  }
}

/** Returns 'new', 'match' or 'changed'. */
export function checkPin(ownerId, email, fingerprint, storage = globalThis.localStorage) {
  const pinned = readPins(ownerId, storage)[normalize(email)]
  if (!pinned) return 'new'
  return pinned === fingerprint ? 'match' : 'changed'
}

export function savePin(ownerId, email, fingerprint, storage = globalThis.localStorage) {
  const pins = { ...readPins(ownerId, storage), [normalize(email)]: fingerprint }
  try {
    storage.setItem(storageKey(ownerId), JSON.stringify(pins))
  } catch {
    // Storage can be unavailable. The next share is then treated as first use.
  }
}
