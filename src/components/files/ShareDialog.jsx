import { useEffect, useState } from 'react'
import { Input } from '../common/Input'
import { Button } from '../common/Button'
import { useAuth } from '../../hooks/useAuth'
import { useToast } from '../../hooks/useToast'
import { authService, fileService, sharingService } from '../../services'
import { checkPin, savePin } from '../../services/keyPins'
import { revokeAndRekey } from '../../services/revokeAndRekey'
import { unwrapFileKey, wrapFileKey } from '../../crypto/fileCrypto'
import { importPublicKey } from '../../crypto/keyManagement'
import { fingerprintPublicKey } from '../../crypto/fingerprint'
import { isValidEmail } from '../../utils/validators'
import './ShareDialog.css'

const PIN_MESSAGES = {
  new: 'First time sharing with this person. Ask them to read you the fingerprint on their Settings page.',
  match: 'Matches the key you used for this person before.',
  changed:
    'This key is different from the one you used before. Do not continue until they confirm the new fingerprint.',
}

export function ShareDialog({ file, onShared }) {
  const { user, privateKey, publicKey } = useAuth()
  const toast = useToast()
  const [email, setEmail] = useState('')
  const [error, setError] = useState(null)
  const [isBusy, setIsBusy] = useState(false)
  // The recipient key under review. Sharing uses exactly the key shown here.
  const [candidate, setCandidate] = useState(null)
  const [confirmedChange, setConfirmedChange] = useState(false)
  const [shares, setShares] = useState([])
  const [isLoadingShares, setIsLoadingShares] = useState(true)
  const [rekeyOnRevoke, setRekeyOnRevoke] = useState(true)
  const [revoking, setRevoking] = useState(null)

  useEffect(() => {
    let cancelled = false
    async function loadShares() {
      setIsLoadingShares(true)
      try {
        const list = await sharingService.listShares({ fileId: file.id })
        if (!cancelled) setShares(list)
      } catch (err) {
        if (!cancelled) setError(err.message || 'Could not load who has access.')
      } finally {
        if (!cancelled) setIsLoadingShares(false)
      }
    }
    loadShares()
    return () => {
      cancelled = true
    }
  }, [file.id])

  function resetCandidate() {
    setCandidate(null)
    setConfirmedChange(false)
  }

  async function handleLookup(e) {
    e.preventDefault()
    setError(null)
    const recipientEmail = email.trim().toLowerCase()

    if (!isValidEmail(recipientEmail)) {
      setError('Enter a valid email address.')
      return
    }
    if (recipientEmail === user.email.toLowerCase()) {
      setError('You already own this file.')
      return
    }

    setIsBusy(true)
    try {
      const { userId, publicKeyB64 } = await authService.lookupPublicKey({ email: recipientEmail })
      const fingerprint = await fingerprintPublicKey(publicKeyB64)
      setConfirmedChange(false)
      setCandidate({
        userId,
        email: recipientEmail,
        publicKeyB64,
        fingerprint,
        status: checkPin(user.id, recipientEmail, fingerprint),
      })
    } catch (err) {
      setError(err.message || 'Could not find that user.')
    } finally {
      setIsBusy(false)
    }
  }

  async function handleShare() {
    setError(null)
    setIsBusy(true)
    try {
      // Recover this file's DEK with the owner's private key, then wrap the same
      // DEK for the recipient. The detail endpoint carries the envelope, so no
      // file bytes are downloaded.
      const raw = await fileService.getDetail({ fileId: file.id })
      const dek = await unwrapFileKey(raw.wrappedKeyB64, privateKey)
      const wrappedKeyB64 = await wrapFileKey(dek, await importPublicKey(candidate.publicKeyB64))

      await sharingService.shareFile({ fileId: file.id, recipientEmail: candidate.email, wrappedKeyB64 })
      savePin(user.id, candidate.email, candidate.fingerprint)

      setShares((current) => [...current, { userId: candidate.userId, email: candidate.email }])
      toast.success(`Shared with ${candidate.email}.`)
      setEmail('')
      resetCandidate()
      onShared?.()
    } catch (err) {
      setError(err.message || 'Could not share this file.')
    } finally {
      setIsBusy(false)
    }
  }

  async function handleRevoke(recipient) {
    setRevoking(recipient.userId)
    try {
      if (rekeyOnRevoke) {
        await revokeAndRekey({
          fileId: file.id,
          revokeEmail: recipient.email,
          shares,
          ownerId: user.id,
          privateKey,
          publicKey,
        })
        toast.success(`Revoked ${recipient.email} and re-encrypted the file.`)
      } else {
        await sharingService.revokeShare({ fileId: file.id, recipientEmail: recipient.email })
        toast.info(`Revoked access for ${recipient.email}.`)
      }
      setShares((current) => current.filter((s) => s.userId !== recipient.userId))
      onShared?.()
    } catch (err) {
      toast.error(err.message || 'Could not revoke access.')
    } finally {
      setRevoking(null)
    }
  }

  const needsConfirmation = candidate?.status === 'changed' && !confirmedChange

  return (
    <div className="share-dialog">
      <form className="share-dialog__form" onSubmit={handleLookup}>
        <Input
          label="Share with (email)"
          type="email"
          placeholder="teammate@example.com"
          value={email}
          onChange={(e) => {
            setEmail(e.target.value)
            resetCandidate()
          }}
          error={error}
        />
        <Button type="submit" isLoading={isBusy && !candidate} size="sm" variant="secondary">
          Check key
        </Button>
      </form>

      {candidate && (
        <div className={`share-dialog__verify share-dialog__verify--${candidate.status}`}>
          <p className="share-dialog__list-label">Key fingerprint for {candidate.email}</p>
          <p className="share-dialog__fingerprint">{candidate.fingerprint}</p>
          <p className="share-dialog__muted">{PIN_MESSAGES[candidate.status]}</p>
          {candidate.status === 'changed' && (
            <label className="share-dialog__confirm">
              <input
                type="checkbox"
                checked={confirmedChange}
                onChange={(e) => setConfirmedChange(e.target.checked)}
              />
              I confirmed this new fingerprint with them
            </label>
          )}
          <Button size="sm" onClick={handleShare} isLoading={isBusy} disabled={needsConfirmation}>
            Share file
          </Button>
        </div>
      )}

      <div className="share-dialog__list">
        <p className="share-dialog__list-label">People with access</p>
        {isLoadingShares && <p className="share-dialog__muted">Loading…</p>}
        {!isLoadingShares && shares.length === 0 && (
          <p className="share-dialog__muted">Only you can access this file.</p>
        )}
        {shares.map((recipient) => (
          <div key={recipient.userId} className="share-dialog__row">
            <span>{recipient.email}</span>
            <button
              type="button"
              className="share-dialog__revoke"
              onClick={() => handleRevoke(recipient)}
              disabled={revoking !== null}
            >
              {revoking === recipient.userId ? 'Revoking…' : 'Revoke'}
            </button>
          </div>
        ))}
      </div>

      {shares.length > 0 && (
        <label className="share-dialog__confirm share-dialog__rekey">
          <input type="checkbox" checked={rekeyOnRevoke} onChange={(e) => setRekeyOnRevoke(e.target.checked)} />
          Re-encrypt with a new key when revoking
        </label>
      )}

      <p className="share-dialog__note">
        Revoking stops future downloads. Re-encrypting also makes any copy of the old file key useless. Neither can
        remove a file the recipient has already saved.
      </p>
    </div>
  )
}
