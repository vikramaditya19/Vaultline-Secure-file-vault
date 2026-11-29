import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Button } from '../components/common/Button'
import { VaultlineLogo } from '../components/common/VaultlineLogo'
import { deriveDemoKeys, encryptDemoFile, openDemoFile, shareDemoFile } from '../demo/demoCrypto'
import { PASSWORD_KDF_ITERATIONS } from '../crypto/passwordAuth'
import { base64ToBuffer } from '../crypto/cryptoUtils'
import { formatBytes } from '../utils/formatters'
import './ProductDemoPage.css'

const STEPS = [
  { label: 'Keys', title: 'One password, two keys', summary: 'The browser turns the password into a login proof and a separate key that never leaves it.' },
  { label: 'Encrypt', title: 'Encrypt a file', summary: 'The file gets its own random key. Contents and filename are encrypted before anything could be sent.' },
  { label: 'Storage', title: 'What the server stores', summary: 'These are the values an upload would send.' },
  { label: 'Share', title: 'Share without re-uploading', summary: 'Only the small file key is wrapped again, for the recipient.' },
  { label: 'Tamper', title: 'Detect tampering', summary: 'Change one bit of the stored file and decryption fails.' },
  { label: 'Audit', title: 'Who can read what', summary: 'Where each item lives, and what this design does not protect.' },
]

const ASSETS = [
  ['Password', 'Typed into the browser', 'No'],
  ['Login proof', 'Sent at sign-in, stored as an Argon2id hash', 'Only the hash'],
  ['Private key', 'Browser memory; stored encrypted', 'No'],
  ['File contents and name', 'Stored encrypted', 'No'],
  ['File size, emails, sharing links', 'Database', 'Yes'],
]

const LIMITS = [
  'A server that sends altered JavaScript could capture passwords and keys.',
  'Files carry no sender signature.',
  'Revoking cannot remove a copy that was already downloaded.',
  'A forgotten password cannot be recovered.',
]

function sampleFile() {
  return new File(
    ['Meeting notes\n\nThe release is planned for Friday. Keep the budget figures private.\n'],
    'meeting-notes.txt',
    { type: 'text/plain' }
  )
}

const short = (value) => `${value.slice(0, 56)}…`

function Facts({ rows }) {
  return (
    <dl className="demo-facts">
      {rows.map(([label, value]) => (
        <div key={label}>
          <dt>{label}</dt>
          <dd>{value}</dd>
        </div>
      ))}
    </dl>
  )
}

export function ProductDemoPage() {
  const navigate = useNavigate()
  const [step, setStep] = useState(0)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  const [password, setPassword] = useState('A long demo password 42')
  const [keys, setKeys] = useState(null)
  const [file, setFile] = useState(sampleFile)
  const [vault, setVault] = useState(null)
  const [share, setShare] = useState(null)
  const [opened, setOpened] = useState(null)

  async function run(task) {
    setBusy(true)
    setError(null)
    try {
      await task()
    } catch (err) {
      setError(err.message || 'That step failed in this browser.')
    } finally {
      setBusy(false)
    }
  }

  const derive = () => run(async () => setKeys(await deriveDemoKeys(password)))
  const encrypt = () =>
    run(async () => {
      setVault(await encryptDemoFile(file))
      setShare(null)
      setOpened(null)
    })

  function chooseFile(event) {
    const chosen = event.target.files?.[0]
    if (!chosen) return
    setFile(chosen)
    setVault(null)
    setShare(null)
    setOpened(null)
  }

  const needsVault = step >= 2 && step <= 4 && !vault
  const current = STEPS[step]

  return (
    <div className="demo">
      <header className="demo__header">
        <Link to="/" className="demo__brand">
          <VaultlineLogo size={28} />
          <span>Vaultline</span>
        </Link>
        <p>Runs entirely in this browser. Nothing is uploaded.</p>
      </header>

      <nav className="demo__steps" aria-label="Demo steps">
        {STEPS.map((item, index) => (
          <button
            key={item.label}
            type="button"
            className={index === step ? 'active' : ''}
            aria-current={index === step ? 'step' : undefined}
            onClick={() => setStep(index)}
          >
            <span>{index + 1}</span>
            {item.label}
          </button>
        ))}
      </nav>

      <main className="demo__main">
        <h1>{current.title}</h1>
        <p className="demo__summary">{current.summary}</p>

        <section className="demo__card">
          {needsVault && (
            <>
              <p>This step needs an encrypted file.</p>
              <Button onClick={encrypt} isLoading={busy}>Encrypt {file.name}</Button>
            </>
          )}

          {step === 0 && (
            <>
              <label className="demo__field">
                Demo password
                <input value={password} onChange={(event) => setPassword(event.target.value)} />
              </label>
              <Button onClick={derive} isLoading={busy} disabled={!password}>Derive keys</Button>
              {keys && (
                <Facts
                  rows={[
                    ['Method', `PBKDF2-SHA-256, ${PASSWORD_KDF_ITERATIONS.toLocaleString()} iterations, then HKDF`],
                    ['Salt (stored on the server)', <code key="salt">{keys.saltB64}</code>],
                    ['Login proof (sent to the server)', <code key="proof">{keys.authProofB64}</code>],
                    ['Wrap key (stays here)', keys.wrapKeyExtractable ? 'Readable by the page' : 'AES-256 key the page can use but cannot read'],
                  ]}
                />
              )}
            </>
          )}

          {step === 1 && (
            <>
              <label className="demo__field">
                File to encrypt
                <input type="file" onChange={chooseFile} />
              </label>
              <p className="demo__note">Selected: {file.name} ({formatBytes(file.size)})</p>
              <Button onClick={encrypt} isLoading={busy}>Encrypt</Button>
              {vault && (
                <Facts
                  rows={[
                    ['File key', 'New random AES-256-GCM key'],
                    ['Encrypted size', `${formatBytes(vault.ciphertext.byteLength)} (12-byte IV and 16-byte tag added)`],
                    ['First bytes', <code key="hex">{Array.from(vault.ciphertext.slice(0, 24), (b) => b.toString(16).padStart(2, '0')).join(' ')}</code>],
                    ['File key wrapped for you', <code key="wrapped">{short(vault.wrappedKeyB64)}</code>],
                  ]}
                />
              )}
            </>
          )}

          {step === 2 && vault && (
            <Facts
              rows={[
                ['Ciphertext file', `${formatBytes(vault.ciphertext.byteLength)} of encrypted bytes`],
                ['encrypted_metadata (name and type)', <code key="meta">{short(vault.encryptedMetadataB64)}</code>],
                ['wrapped_key', <code key="key">{short(vault.wrappedKeyB64)}</code>],
                ['size_bytes (visible to the server)', vault.sizeBytes.toLocaleString()],
              ]}
            />
          )}

          {step === 3 && vault && (
            <>
              <Button onClick={() => run(async () => setShare(await shareDemoFile(vault)))} isLoading={busy}>
                Share with a new recipient
              </Button>
              {share && (
                <Facts
                  rows={[
                    ['Recipient key fingerprint', <code key="fp">{share.fingerprint}</code>],
                    ['New envelope', `${base64ToBuffer(share.wrappedKeyB64).byteLength} bytes`],
                    ['File bytes uploaded again', '0'],
                    ['Recipient opened it and read the name', share.filenameSeenByRecipient],
                  ]}
                />
              )}
            </>
          )}

          {step === 4 && vault && (
            <>
              <div className="demo__row">
                <Button onClick={() => run(async () => setOpened(await openDemoFile(vault)))} disabled={busy}>
                  Decrypt
                </Button>
                <Button variant="secondary" onClick={() => run(async () => setOpened(await openDemoFile(vault, { tamper: true })))} disabled={busy}>
                  Flip one bit, then decrypt
                </Button>
              </div>
              {opened?.ok && (
                <div className="demo__result demo__result--ok" role="status">
                  <b>Decrypted. The authentication tag matched.</b>
                  <pre>{opened.preview}</pre>
                </div>
              )}
              {opened && !opened.ok && (
                <div className="demo__result demo__result--bad" role="status">
                  <b>Rejected ({opened.errorName}).</b>
                  <p>The browser returned no plaintext because the file had been changed.</p>
                </div>
              )}
            </>
          )}

          {step === 5 && (
            <>
              <table className="demo__table">
                <thead>
                  <tr><th>Item</th><th>Where it lives</th><th>Server can read it</th></tr>
                </thead>
                <tbody>
                  {ASSETS.map(([item, place, readable]) => (
                    <tr key={item}><td>{item}</td><td>{place}</td><td>{readable}</td></tr>
                  ))}
                </tbody>
              </table>
              <h2>Not protected</h2>
              <ul>
                {LIMITS.map((limit) => <li key={limit}>{limit}</li>)}
              </ul>
            </>
          )}

          {error && <p className="demo__error" role="alert">{error}</p>}
        </section>

        <div className="demo__controls">
          {step > 0 ? <Button variant="secondary" onClick={() => setStep(step - 1)}>Previous</Button> : <span />}
          {step < STEPS.length - 1 ? (
            <Button onClick={() => setStep(step + 1)}>Next: {STEPS[step + 1].label}</Button>
          ) : (
            <Button onClick={() => navigate('/register')}>Create an account</Button>
          )}
        </div>
      </main>
    </div>
  )
}

export default ProductDemoPage
