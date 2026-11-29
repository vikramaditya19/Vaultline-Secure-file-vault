import { useState, useId, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button } from '../components/common/Button'
import { AmbientBackground } from '../components/common/AmbientBackground'
import { VaultlineLogo } from '../components/common/VaultlineLogo'
import { encryptSample } from '../demo/demoCrypto'
import { generateUserKeyPair } from '../crypto/keyManagement'
import './LandingPage.css'

const SAMPLE_FILES = [
  {
    name: 'Q3_Financial_Audit.pdf',
    size: 'sample text',
    type: 'application/pdf',
    plaintextExcerpt: 'CONFIDENTIAL: Q3 Operating Revenue $4.82M. Margin 68.4%. Audit status: Clean.',
  },
  {
    name: 'source_code_archive.tar.gz',
    size: 'sample text',
    type: 'application/gzip',
    plaintextExcerpt: 'export default function decryptFileContent(ciphertext, dek) { return window.crypto.subtle... }',
  },
  {
    name: 'patient_mri_scan.dcm',
    size: 'sample text',
    type: 'application/dicom',
    plaintextExcerpt: 'PATIENT_ID: 94029-A // SCAN: Cranial Axial T1-Weighted // CONTRAST: None // DIAGNOSIS: Normal',
  },
]

const COMPARISONS = [
  {
    metric: 'Where is your file locked?',
    traditional: 'On the company’s servers',
    vaultline: 'In your browser, before upload',
  },
  {
    metric: 'Does your password reach the server?',
    traditional: 'Usually, to sign you in',
    vaultline: 'No, only a one-way proof made from it',
  },
  {
    metric: 'Can the company open your files?',
    traditional: 'Usually, because it holds the keys',
    vaultline: 'No, it only holds scrambled data',
  },
  {
    metric: 'How does sharing work?',
    traditional: 'The company grants the access',
    vaultline: 'Your browser locks a key for that person',
  },
  {
    metric: 'What if a file is altered?',
    traditional: 'You rely on the company’s checks',
    vaultline: 'The file refuses to open',
  },
]

export function LandingPage() {
  const navigate = useNavigate()
  const [activeFile, setActiveFile] = useState(0)
  const [encrypting, setEncrypting] = useState(false)
  const [sealed, setSealed] = useState(null)
  const [failed, setFailed] = useState(false)
  const keyPairRef = useRef(null)
  const [inspectMode, setInspectMode] = useState('client') // 'client' or 'server'
  const [activeFaq, setActiveFaq] = useState(null)
  const fileSelectorId = useId()

  const currentSample = SAMPLE_FILES[activeFile]

  const encryptionDone = sealed?.name === currentSample.name

  async function runEncryption() {
    setEncrypting(true)
    setSealed(null)
    setFailed(false)
    try {
      keyPairRef.current ??= generateUserKeyPair()
      const { publicKey } = await keyPairRef.current
      const result = await encryptSample(currentSample.name, currentSample.plaintextExcerpt, publicKey)
      setSealed({ ...result, name: currentSample.name })
      setInspectMode('server')
    } catch (err) {
      console.error('Sample encryption failed:', err)
      setFailed(true)
    } finally {
      setEncrypting(false)
    }
  }

  return (
    <div className="landing-page">
      <AmbientBackground />

      <header className="landing-nav-wrap">
        <nav className="landing-nav" aria-label="Main navigation">
          <a className="landing-brand" href="#top">
            <VaultlineLogo size={30} />
            <span>Vaultline</span>
          </a>
          <div className="landing-nav__links">
            <a href="#demo-preview">Try It</a>
            <a href="#comparison">Compare</a>
            <a href="#security">How It Works</a>
            <a href="#faq">Questions</a>
          </div>
          <div className="landing-nav__actions">
            <button className="text-link" onClick={() => navigate('/demo')}>
              Try the demo ↗
            </button>
            <Button variant="secondary" size="sm" onClick={() => navigate('/login')}>
              Sign In
            </Button>
            <Button size="sm" onClick={() => navigate('/register')}>
              Create vault
            </Button>
          </div>
        </nav>
      </header>

      <main>
        {/* HERO SECTION */}
        <section className="landing-hero" id="top">
          <div className="hero-kicker">
            <span className="hero-badge">ENCRYPTED FILE VAULT</span>
            <span className="hero-divider">•</span>
            <span>Locked on your device before upload</span>
          </div>

          <h1 className="hero-title">
            The cloud should store your data.<br />
            <em>Never hold your keys.</em>
          </h1>

          <p className="hero-lead">
            Vaultline locks every file inside your browser, then uploads it. Only you and the people
            you choose can open it. Our server just keeps the scrambled copy.
          </p>

          <div className="hero-actions">
            <Button size="lg" onClick={() => navigate('/register')}>
              Create your vault <span>→</span>
            </Button>
            <Button variant="secondary" size="lg" onClick={() => navigate('/demo')}>
              Try the demo ↗
            </Button>
          </div>

          <div className="hero-stats">
            <div className="stat-card">
              <span className="stat-val">0 B</span>
              <span className="stat-label">of your file readable by the server</span>
            </div>
            <div className="stat-card">
              <span className="stat-val">3072-bit</span>
              <span className="stat-label">RSA keys protect every share</span>
            </div>
            <div className="stat-card">
              <span className="stat-val">600,000</span>
              <span className="stat-label">rounds that slow password guessing</span>
            </div>
            <div className="stat-card">
              <span className="stat-val">128-bit</span>
              <span className="stat-label">seal that catches any change</span>
            </div>
          </div>
        </section>

        {/* INTERACTIVE CLIENT VS SERVER CRYPTO SIMULATOR */}
        <section className="crypto-sandbox-section" id="demo-preview">
          <div className="section-head">
            <span className="section-eyebrow">TRY IT HERE · AES-256-GCM</span>
            <h2>Lock a file and see what the server gets</h2>
            <p>
              Pick a sample and lock it. The encryption is real and happens right here in your browser.
            </p>
          </div>

          <div className="sandbox-container">
            <div className="sandbox-controls">
              <div className="control-group">
                <span className="control-label" id={fileSelectorId}>Pick a sample file</span>
                <div className="file-selector" role="group" aria-labelledby={fileSelectorId}>
                  {SAMPLE_FILES.map((f, i) => (
                    <button
                      key={f.name}
                      className={`file-btn ${activeFile === i ? 'active' : ''}`}
                      disabled={encrypting}
                      onClick={() => {
                        setActiveFile(i)
                        setSealed(null)
                        setFailed(false)
                        setInspectMode('client')
                      }}
                    >
                      <span className="file-btn__name">{f.name}</span>
                      <span className="file-btn__size">{f.size}</span>
                    </button>
                  ))}
                </div>
              </div>

              <div className="sandbox-action">
                <Button onClick={runEncryption} disabled={encrypting}>
                  {encrypting ? 'Locking…' : encryptionDone ? 'Lock it again' : 'Lock this file →'}
                </Button>
                <span role="status" className={failed ? 'crypto-error' : 'crypto-success-indicator'}>
                  {failed && 'That did not work. Please try again.'}
                  {encryptionDone && '✓ Locked. This is all the server would get.'}
                </span>
              </div>
            </div>

            <div className="sandbox-preview">
              <div className="perspective-toggle">
                <button
                  className={inspectMode === 'client' ? 'active' : ''}
                  onClick={() => setInspectMode('client')}
                >
                  <span className="indicator-dot client" /> What you see
                </button>
                <button
                  className={inspectMode === 'server' ? 'active' : ''}
                  onClick={() => setInspectMode('server')}
                >
                  <span className="indicator-dot server" /> What the server sees
                </button>
              </div>

              {inspectMode === 'client' ? (
                <div className="terminal-view client-view">
                  <div className="terminal-head">
                    <span className="circle red" />
                    <span className="circle yellow" />
                    <span className="circle green" />
                    <span className="terminal-title">your-browser://private</span>
                  </div>
                  <div className="terminal-body">
                    <p className="code-comment">// Your file, readable on your device</p>
                    <p className="code-lead">NAME: <strong>{currentSample.name}</strong></p>
                    <p className="code-lead">CONTENTS:</p>
                    <pre className="code-snippet">{currentSample.plaintextExcerpt}</pre>

                    <div className="key-derivation-callout">
                      <p className="code-comment">// A new key, made just for this file</p>
                      <code>KEY: {encryptionDone ? `${sealed.keyHex}…` : 'made when you lock the file'}</code>
                      <small>Made in your browser. It is never saved on this computer or sent unlocked.</small>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="terminal-view server-view">
                  <div className="terminal-head">
                    <span className="circle red" />
                    <span className="circle yellow" />
                    <span className="circle green" />
                    <span className="terminal-title">vaultline-server://storage</span>
                  </div>
                  <div className="terminal-body">
                    {encryptionDone ? (
                      <>
                        <p className="code-comment">// Everything stored for this file</p>
                        <div className="kv-row">
                          <span>saved as:</span>
                          <code>{sealed.storageName}</code>
                        </div>
                        <div className="kv-row">
                          <span>name and type:</span>
                          <code>{`${sealed.encryptedMetadataB64.substring(0, 28)}… (scrambled)`}</code>
                        </div>
                        <div className="kv-row">
                          <span>file key:</span>
                          <code>{`${sealed.wrappedKeyB64.substring(0, 28)}… (locked)`}</code>
                        </div>
                        <div className="kv-row full">
                          <span>contents:</span>
                          <pre className="hex-block">{sealed.cipherHex}</pre>
                        </div>
                        <div className="zero-knowledge-badge">
                          <strong>THE SERVER CANNOT READ THIS</strong>
                          <span>Not even the people who run it.</span>
                        </div>
                      </>
                    ) : (
                      <p className="server-empty">
                        Nothing here yet. Lock the file to see what the server would get.
                      </p>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        </section>

        {/* COMPARISON MATRIX */}
        <section className="landing-comparison" id="comparison">
          <div className="section-head">
            <span className="section-eyebrow">SIDE BY SIDE</span>
            <h2>Most cloud drives can open your files</h2>
            <p>
              They usually lock files on their own servers and keep the keys. With Vaultline the keys
              stay with you.
            </p>
          </div>

          <div className="comparison-table-wrapper">
            <table className="comparison-table">
              <thead>
                <tr>
                  <th>The question</th>
                  <th>Typical cloud drive</th>
                  <th>Vaultline</th>
                </tr>
              </thead>
              <tbody>
                {COMPARISONS.map((row) => (
                  <tr key={row.metric}>
                    <td><strong>{row.metric}</strong></td>
                    <td className="comparison-bad">
                      <span className="icon-bad">✗</span> {row.traditional}
                    </td>
                    <td className="comparison-good">
                      <span className="icon-good">✓</span> {row.vaultline}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* CORE FEATURES */}
        <section className="landing-features" id="security">
          <div className="section-head">
            <span className="section-eyebrow">HOW IT WORKS</span>
            <h2>Four things that keep your files private</h2>
          </div>

          <div className="features-grid">
            <div className="feature-card">
              <div className="feature-card__badge">01 / PBKDF2 + HKDF</div>
              <h3>Your password stays with you</h3>
              <p>
                It becomes two separate keys on your device. One signs you in. The other opens your files and never leaves.
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-card__badge">02 / RSA-3072 ENVELOPES</div>
              <h3>Share without uploading again</h3>
              <p>
                Your browser locks a small copy of the file key for the other person. Only they can open it, and the file stays where it is.
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-card__badge">03 / AES-GCM SEAL</div>
              <h3>Changes are caught</h3>
              <p>
                Every file carries a seal. Alter even one byte, on the way or on the server, and the file refuses to open.
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-card__badge">04 / MEMORY-ONLY KEYS</div>
              <h3>Nothing left behind</h3>
              <p>
                Your unlocked keys live only in the open tab. Close it or sign out and they are gone.
              </p>
            </div>
          </div>
        </section>

        {/* QUESTIONS */}
        <section className="landing-faq" id="faq">
          <div className="section-head">
            <span className="section-eyebrow">GOOD TO KNOW</span>
            <h2>Common questions</h2>
          </div>

          <div className="faq-accordion">
            {[
              {
                q: 'Can the people running the server read my files?',
                a: 'No. The server only has scrambled files, and the key to each one is locked with your own key. Opening that takes your password, which the server never receives.',
              },
              {
                q: 'How can I share a file without giving away my password?',
                a: 'Every file has its own key. Your browser locks a copy of that key so only the other person can open it, and sends them that copy. Your password and your other files stay private.',
              },
              {
                q: 'What if someone changes my file?',
                a: 'It will not open. Each file carries a seal, and if even one byte is different, the seal no longer matches.',
              },
              {
                q: 'Why am I asked for my password again after closing the tab?',
                a: 'Your unlocked keys are never saved on the computer, so they disappear with the tab. Typing your password brings them back.',
              },
            ].map((faq, i) => (
              <div
                key={faq.q}
                className={`faq-item ${activeFaq === i ? 'open' : ''}`}
                onClick={() => setActiveFaq(activeFaq === i ? null : i)}
              >
                <button type="button" className="faq-question" aria-expanded={activeFaq === i}>
                  <span>{faq.q}</span>
                  <span className="faq-toggle" aria-hidden="true">{activeFaq === i ? '−' : '+'}</span>
                </button>
                {activeFaq === i && <p className="faq-answer">{faq.a}</p>}
              </div>
            ))}
          </div>
        </section>

        {/* CALL TO ACTION */}
        <section className="landing-cta">
          <div>
            <p>READY WHEN YOU ARE</p>
            <h2>Ready to experience<br /><em>true privacy?</em></h2>
          </div>
          <div className="cta-actions">
            <Button size="lg" onClick={() => navigate('/register')}>
              Create your vault <span>→</span>
            </Button>
            <button className="text-link white-text" onClick={() => navigate('/demo')}>
              Try the demo ↗
            </button>
          </div>
        </section>
      </main>

      <footer className="landing-footer">
        <a className="landing-brand" href="#top">
          <VaultlineLogo size={32} />
          <span>Vaultline</span>
        </a>
        <p>A zero-knowledge file vault • MIT License</p>
        <small>© 2026 Ishjaap Singh, Vikramaditya, Sukhansh Mittal</small>
      </footer>
    </div>
  )
}

export default LandingPage
