import { authService } from './authService'
import { fileService } from './fileService'
import { checkPin, savePin } from './keyPins'
import { reencryptFile } from '../crypto/rotation'
import { fingerprintPublicKey } from '../crypto/fingerprint'

/**
 * Removes one person's access and re-encrypts the file for everyone else.
 * Stops before changing anything if a remaining recipient's key has changed.
 */
export async function revokeAndRekey({ fileId, revokeEmail, shares, ownerId, privateKey, publicKey }) {
  const recipients = await Promise.all(
    shares
      .filter((share) => share.email !== revokeEmail)
      .map(async ({ email }) => {
        const { publicKeyB64 } = await authService.lookupPublicKey({ email })
        const fingerprint = await fingerprintPublicKey(publicKeyB64)
        if (checkPin(ownerId, email, fingerprint) === 'changed') {
          throw new Error(`The key for ${email} has changed. Confirm it with them, or revoke their access first.`)
        }
        return { email, publicKeyB64, fingerprint }
      })
  )

  const current = await fileService.download({ fileId })
  const rotated = await reencryptFile({ ...current, privateKey, ownerPublicKey: publicKey, recipients })
  await fileService.rotate({ fileId, revokeEmail, ...rotated })

  for (const { email, fingerprint } of recipients) savePin(ownerId, email, fingerprint)
}
