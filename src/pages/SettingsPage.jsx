import { useEffect, useState } from 'react'
import { useAuth } from '../hooks/useAuth'
import { fingerprintPublicKey } from '../crypto/fingerprint'
import { exportPublicKey } from '../crypto/keyManagement'
import { ChangePasswordForm } from '../components/settings/ChangePasswordForm'
import './SettingsPage.css'

export function SettingsPage() {
  const { user, publicKey } = useAuth()
  const [fingerprint, setFingerprint] = useState(null)

  useEffect(() => {
    let cancelled = false
    async function load() {
      try {
        const publicKeyB64 = await exportPublicKey(publicKey)
        const fp = await fingerprintPublicKey(publicKeyB64)
        if (!cancelled) setFingerprint(fp)
      } catch {
        if (!cancelled) setFingerprint(null)
      }
    }
    load()
    return () => {
      cancelled = true
    }
  }, [publicKey])

  return (
    <div className="settings-page">
      <section className="settings-section">
        <h2 className="settings-section__title">Account</h2>
        <div className="settings-row">
          <span className="settings-row__label">Email</span>
          <span className="settings-row__value">{user.email}</span>
        </div>
        <div className="settings-row">
          <span className="settings-row__label">Key fingerprint</span>
          <span className="settings-row__value mono">{fingerprint ?? '—'}</span>
        </div>
        <p className="settings-note">
          People sharing with you can compare this fingerprint with the one shown in their share window. It is
          computed from your private key in this browser.
        </p>
      </section>

      <section className="settings-section">
        <h2 className="settings-section__title">Encryption</h2>
        <p className="settings-note">
          Files are encrypted with AES-256-GCM using a fresh key per file. Your private key is protected by your
          password and never leaves this browser unencrypted.
        </p>
      </section>

      <section className="settings-section">
        <h2 className="settings-section__title">Change password</h2>
        <p className="settings-note">
          Your private key is re-encrypted with the new password in this browser. Files and shares are unaffected.
          A forgotten password still cannot be reset.
        </p>
        <ChangePasswordForm />
      </section>
    </div>
  )
}
