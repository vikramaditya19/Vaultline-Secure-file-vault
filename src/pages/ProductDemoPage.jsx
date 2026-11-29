import { useState, useRef, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button } from '../components/common/Button'
import { AmbientBackground } from '../components/common/AmbientBackground'
import { VaultlineLogo } from '../components/common/VaultlineLogo'
import { generateFileKey, encryptFile, decryptFileContent, decryptFileMetadata, wrapFileKey } from '../crypto/fileCrypto'
import { generateUserKeyPair, exportPublicKey } from '../crypto/keyManagement'
import { deriveDemoKeys, shareDemoFile } from '../demo/demoCrypto'
import { guideFor, readablePreview } from '../demo/demoGuide'
import './ProductDemoPage.css'

// --- UNIFORM SVG ICONS (Consistent 20x20 viewBox, 1.75 stroke-width) ---
function IconKey({ className = 'icon' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="7.5" cy="15.5" r="5.5" />
      <path d="m21 2-9.6 9.6" />
      <path d="m15.5 7.5 3 3" />
    </svg>
  )
}

function IconShield({ className = 'icon' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
    </svg>
  )
}

function IconShare({ className = 'icon' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="18" cy="5" r="3" />
      <circle cx="6" cy="12" r="3" />
      <circle cx="18" cy="19" r="3" />
      <line x1="8.59" y1="13.51" x2="15.42" y2="17.49" />
      <line x1="15.41" y1="6.51" x2="8.59" y2="10.49" />
    </svg>
  )
}

function IconFile({ className = 'icon' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
      <polyline points="14 2 14 8 20 8" />
      <line x1="16" y1="13" x2="8" y2="13" />
      <line x1="16" y1="17" x2="8" y2="17" />
      <polyline points="10 9 9 9 8 9" />
    </svg>
  )
}

function IconDatabase({ className = 'icon' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
      <ellipse cx="12" cy="5" rx="9" ry="3" />
      <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3" />
      <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" />
    </svg>
  )
}

function IconServer({ className = 'icon' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
      <rect x="2" y="2" width="20" height="8" rx="2" ry="2" />
      <rect x="2" y="14" width="20" height="8" rx="2" ry="2" />
      <line x1="6" y1="6" x2="6.01" y2="6" />
      <line x1="6" y1="18" x2="6.01" y2="18" />
    </svg>
  )
}

function IconUpload({ className = 'icon' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
      <polyline points="17 8 12 3 7 8" />
      <line x1="12" y1="3" x2="12" y2="15" />
    </svg>
  )
}

function IconCheck({ className = 'icon' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="20 6 9 17 4 12" />
    </svg>
  )
}

function IconAlert({ className = 'icon' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10" />
      <line x1="12" y1="8" x2="12" y2="12" />
      <line x1="12" y1="16" x2="12.01" y2="16" />
    </svg>
  )
}

const DEMO_CHAPTERS = [
  {
    id: 'keys',
    label: 'Your Password',
    term: 'Key derivation',
    icon: IconKey,
    title: 'One password, two separate keys',
    summary: 'You are Max Verstappen. Your browser turns one password into two keys: one signs you in, the other locks your files. The server only ever sees the first.',
  },
  {
    id: 'encrypt',
    label: 'Lock a File',
    term: 'Encryption',
    icon: IconShield,
    title: 'Lock the file before it leaves your computer',
    summary: 'Your browser scrambles the file with a brand-new key, then locks that key so only you can use it.',
  },
  {
    id: 'journey',
    label: 'What Gets Stored',
    term: 'Storage',
    icon: IconServer,
    title: 'What the server actually receives',
    summary: 'Follow your file from the browser to the server. After step 1 it stays scrambled the whole way.',
  },
  {
    id: 'share',
    label: 'Share It',
    term: 'Zero-copy sharing',
    icon: IconShare,
    title: 'Share a file without sending it again',
    summary: 'To let a teammate in, your browser locks a copy of the small file key just for them. The file itself stays where it is.',
  },
  {
    id: 'decrypt',
    label: 'Try to Break It',
    term: 'Tamper detection',
    icon: IconAlert,
    title: 'Open the file, then try to tamper with it',
    summary: 'Open it the normal way. Then change one byte and watch it get refused.',
  },
  {
    id: 'audit',
    label: 'Who Sees What',
    term: 'Security audit',
    icon: IconDatabase,
    title: 'Who can see what',
    summary: 'What your browser holds, what the server holds, and which attacks are blocked.',
  },
]

const PRESET_DOCS = [
  { id: 'aero', name: 'RB20_Floor_Aerodynamic_Telemetry_Monza.telemetry', mime: 'application/octet-stream' },
  { id: 'engine', name: 'Honda_RBPT_PowerUnit_Mapping_Q3.bin', mime: 'application/octet-stream' },
  { id: 'strategy', name: 'Monaco_GP_Overcut_Strategy_Simulation.strategy', mime: 'application/json' },
]

const RECIPIENTS = [
  { email: 'adrian.newey@redbullracing.f1', name: 'Adrian Newey', short: 'Adrian', role: 'Chief Technical Officer' },
  { email: 'gp.lambiase@redbullracing.f1', name: 'Gianpiero Lambiase (GP)', short: 'GP', role: 'Head of Race Engineering' },
  { email: 'christian.horner@redbullracing.f1', name: 'Christian Horner', short: 'Christian', role: 'Team Principal & CEO' },
]

const START_PASSWORD = 'simply-lovely-world-champion-1'
const START_ITERATIONS = 600000

// The text inside each sample file.
function sampleText(name) {
  return (
    `ORACLE RED BULL RACING // STRICTLY CONFIDENTIAL\n` +
    `CAR: RB20 #01 (MAX VERSTAPPEN)\n` +
    `FILE: ${name}\n` +
    `Front wing downforce +12.4%, diff high-speed entry +2, ERS deployment strat 2.`
  )
}

function formatSize(bytes) {
  return bytes > 1024 * 1024
    ? `${(bytes / (1024 * 1024)).toFixed(2)} MB`
    : `${(bytes / 1024).toFixed(1)} KB`
}

export function ProductDemoPage() {
  const navigate = useNavigate()
  const fileInputRef = useRef(null)
  const navRef = useRef(null)
  const demoMainRef = useRef(null)
  const stageRef = useRef(null)
  const [chapterIndex, setChapterIndex] = useState(0)
  const [leftChapters, setLeftChapters] = useState(() => new Set())
  const [problem, setProblem] = useState('')

  // Step 1: keys
  const [password, setPassword] = useState(START_PASSWORD)
  const [iterations, setIterations] = useState(START_ITERATIONS)
  const [deriving, setDeriving] = useState(false)
  const [keys, setKeys] = useState(null)
  const [keysFrom, setKeysFrom] = useState(null)
  const keyPairRef = useRef(null)

  // Step 2: encryption
  const [activeDoc, setActiveDoc] = useState(PRESET_DOCS[0])
  const [customFile, setCustomFile] = useState(null)
  const [encrypting, setEncrypting] = useState(false)
  const [cryptoResult, setCryptoResult] = useState(null)
  const [userPublicKeyB64, setUserPublicKeyB64] = useState('')
  const [wireTab, setWireTab] = useState('payload')
  const encryptionRef = useRef(null)

  // Step 4: sharing
  const [recipientIndex, setRecipientIndex] = useState(0)
  const [sharingStatus, setSharingStatus] = useState('idle')
  const [shares, setShares] = useState({})

  // Step 5: opening and tampering
  const [tamperMode, setTamperMode] = useState(false)
  const [decryptState, setDecryptState] = useState('idle') // 'idle' | 'decrypting' | 'success' | 'corrupted'
  const [decryptedInfo, setDecryptedInfo] = useState(null)
  const [errorMessage, setErrorMessage] = useState('')
  const [tamperBlocked, setTamperBlocked] = useState(false)

  // Step 6: audit
  const [auditTab, setAuditTab] = useState('ram')

  const currentChapter = DEMO_CHAPTERS[chapterIndex]
  const currentRecipient = RECIPIENTS[recipientIndex]
  const sharing = sharingStatus === 'fetching_key' || sharingStatus === 'rewrapping'
  const working = encrypting || sharing || decryptState === 'decrypting'
  const keysAreCurrent = keysFrom?.password === password && keysFrom?.iterations === iterations
  const plainSize = activeDoc.rawFile?.size ?? new TextEncoder().encode(sampleText(activeDoc.name)).length

  const completed = {
    keys: leftChapters.has('keys'),
    encrypt: Boolean(cryptoResult),
    journey: leftChapters.has('journey'),
    share: Object.keys(shares).length > 0,
    decrypt: tamperBlocked,
    audit: false,
  }

  const guide = guideFor(currentChapter.id, {
    problem,
    password,
    deriving: deriving || (!keys && keysAreCurrent),
    keysAreCurrent,
    encrypting,
    encrypted: Boolean(cryptoResult),
    sharing,
    shared: Boolean(shares[currentRecipient.email]),
    recipientName: currentRecipient.short,
    opening: decryptState === 'decrypting' || (currentChapter.id === 'decrypt' && encrypting),
    decryptState,
    tamperMode,
    tamperBlocked,
  })
  const nextChapter = DEMO_CHAPTERS[chapterIndex + 1]

  function goToChapter(index) {
    setLeftChapters((seen) => new Set(seen).add(currentChapter.id))
    setProblem('')
    setChapterIndex(index)
  }

  // Every step starts at the top, with its tab in view on small screens.
  useEffect(() => {
    demoMainRef.current?.scrollTo({ top: 0, left: 0, behavior: 'instant' })
    stageRef.current?.scrollTo({ top: 0, left: 0, behavior: 'instant' })
    window.scrollTo({ top: 0, left: 0 })
    const nav = navRef.current
    const tab = nav?.children[chapterIndex]
    if (tab) {
      nav.scrollLeft += tab.getBoundingClientRect().left - nav.getBoundingClientRect().left - 8
    }
  }, [chapterIndex])

  // Initialize a real RSA-OAEP 3072-bit keypair for Max Verstappen on mount
  useEffect(() => {
    let mounted = true
    keyPairRef.current = generateUserKeyPair()
    async function initKey() {
      try {
        const pair = await keyPairRef.current
        const pubB64 = await exportPublicKey(pair.publicKey)
        if (mounted) {
          setUserPublicKeyB64(pubB64)
        }
      } catch (err) {
        console.error('Failed generating demo keypair:', err)
      }
    }
    initKey()
    return () => { mounted = false }
  }, [])

  // Show real values on the first step as soon as the page opens.
  useEffect(() => {
    let mounted = true
    deriveDemoKeys(START_PASSWORD, START_ITERATIONS)
      .then((result) => {
        if (!mounted) return
        setKeys(result)
        setKeysFrom({ password: START_PASSWORD, iterations: START_ITERATIONS })
      })
      .catch((err) => console.error('Demo key derivation failed:', err))
    return () => { mounted = false }
  }, [])

  // The storage step needs a locked file to show, so make one if there is none yet.
  useEffect(() => {
    if (chapterIndex === 2 && !cryptoResult) executeRealEncryption()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chapterIndex, cryptoResult])

  // A new file starts the later steps over.
  function selectDoc(doc, file = null) {
    setActiveDoc(doc)
    setCustomFile(file)
    setCryptoResult(null)
    setShares({})
    setSharingStatus('idle')
    setDecryptState('idle')
    setDecryptedInfo(null)
    setTamperMode(false)
    setTamperBlocked(false)
    setProblem('')
  }

  // Handle custom file upload by user
  function handleCustomFileUpload(e) {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file) return
    selectDoc({
      id: 'custom-' + Date.now(),
      name: file.name,
      mime: file.type || 'application/octet-stream',
      isCustom: true,
      rawFile: file,
    }, file)
  }

  // Step 1: real PBKDF2 and HKDF with the chosen password and rounds
  async function triggerDerivation() {
    if (!password || deriving) return
    setDeriving(true)
    setProblem('')
    try {
      setKeys(await deriveDemoKeys(password, iterations))
      setKeysFrom({ password, iterations })
    } catch (err) {
      console.error('Demo key derivation failed:', err)
      setProblem('Your browser could not make the keys. Please try again.')
    } finally {
      setDeriving(false)
    }
  }

  // Step 2: real AES-256-GCM encryption. Callers that arrive while it runs share the same result.
  function executeRealEncryption() {
    if (!encryptionRef.current) {
      encryptionRef.current = encryptActiveDoc().finally(() => { encryptionRef.current = null })
    }
    return encryptionRef.current
  }

  async function encryptActiveDoc() {
    setEncrypting(true)
    setProblem('')
    try {
      const fileToEncrypt = activeDoc.rawFile
        ?? new File([new TextEncoder().encode(sampleText(activeDoc.name))], activeDoc.name, { type: activeDoc.mime })

      // 1. Generate real random AES-256 DEK
      const dek = await generateFileKey()

      // 2. Encrypt file using real Web Crypto subtle API
      const encResult = await encryptFile(fileToEncrypt, dek)

      // 3. Wrap DEK with Max Verstappen's RSA-3072 public key
      const owner = await keyPairRef.current
      const wrappedB64 = await wrapFileKey(dek, owner.publicKey)

      // 4. Keep short samples of the file before and after, to compare on screen
      const before = readablePreview(new Uint8Array(await fileToEncrypt.slice(0, 400).arrayBuffer()))
      const hexSlice = Array.from(encResult.ciphertext.slice(0, 32))
        .map(b => b.toString(16).padStart(2, '0'))
        .join(' ')

      const result = {
        dek,
        ciphertext: encResult.ciphertext,
        encryptedMetadataB64: encResult.encryptedMetadataB64,
        sizeBytes: encResult.sizeBytes,
        plainPreview: before,
        hexPreview: hexSlice,
        wrappedKeyB64: wrappedB64,
        storageName: `${crypto.randomUUID()}.enc`,
      }
      setCryptoResult(result)
      setShares({})
      setSharingStatus('idle')
      setDecryptState('idle')
      return result
    } catch (err) {
      console.error('Real encryption failed:', err)
      setProblem('Your browser could not lock this file. Try a smaller file or one of the samples.')
      return null
    } finally {
      setEncrypting(false)
    }
  }

  // Step 4: zero-copy sharing. The file key is really re-wrapped for a new recipient key.
  async function triggerShare() {
    const recipient = currentRecipient
    setSharingStatus('fetching_key')
    setProblem('')
    try {
      const encrypted = cryptoResult ?? (await executeRealEncryption())
      if (!encrypted) throw new Error('Encryption did not complete.')
      setSharingStatus('rewrapping')
      const share = await shareDemoFile({ ...encrypted, owner: await keyPairRef.current })
      setShares((current) => ({ ...current, [recipient.email]: share }))
      setSharingStatus('shared')
    } catch (err) {
      console.error('Demo sharing failed:', err)
      setProblem('Sharing failed. Please try again.')
      setSharingStatus('idle')
    }
  }

  // Step 5: real decryption and tamper detection
  async function executeRealDecryption(tamper) {
    setTamperMode(tamper)
    const encrypted = cryptoResult ?? (await executeRealEncryption())
    if (!encrypted) return
    setDecryptState('decrypting')
    setErrorMessage('')

    try {
      let testCiphertext = encrypted.ciphertext

      if (tamper) {
        // CORRUPT 1 BYTE: tamper with the 19th byte of the ciphertext buffer
        testCiphertext = new Uint8Array(encrypted.ciphertext)
        testCiphertext[18] ^= 0x55 // Flip bits
      }

      // Real Web Crypto AES-GCM Decryption
      const plaintextBuffer = await decryptFileContent(testCiphertext, encrypted.dek)
      const meta = await decryptFileMetadata(encrypted.encryptedMetadataB64, encrypted.dek)

      setDecryptedInfo({
        filename: meta.filename,
        sizeBytes: meta.sizeBytes,
        mimeType: meta.mimeType,
        previewText: readablePreview(new Uint8Array(plaintextBuffer)),
      })
      setDecryptState('success')
    } catch (err) {
      // Real DOMException caught from Web Crypto engine!
      console.error('Tampering caught by Web Crypto:', err)
      setErrorMessage(`${err.name}: ${err.message || 'The operation failed for an operation-specific reason (AES-GCM Authentication Tag Mismatch)'}`)
      setDecryptState('corrupted')
      setTamperBlocked(true)
    }
  }

  const guideActions = {
    derive: triggerDerivation,
    encrypt: executeRealEncryption,
    share: triggerShare,
    openClean: () => executeRealDecryption(false),
    openDamaged: () => executeRealDecryption(true),
  }

  // Short status shown in the top bar
  const liveStatusBadge = {
    keys: keys && !deriving ? 'Keys ready' : 'Making keys…',
    encrypt: cryptoResult ? 'File locked' : 'File not locked yet',
    journey: 'Server sees only scrambled data',
    share: shares[currentRecipient.email] ? `Shared with ${currentRecipient.short}` : 'Not shared yet',
    decrypt: { corrupted: 'Damaged file blocked', success: 'File opened' }[decryptState] ?? 'Not opened yet',
    audit: 'Final check',
  }[currentChapter.id]

  return (
    <div className="product-demo">
      <AmbientBackground />

      {/* SIDEBAR NAVIGATION */}
      <aside className="demo-sidebar">
        <button className="demo-brand" onClick={() => navigate('/')}>
          <VaultlineLogo size={32} />
          <span>Vaultline</span>
        </button>
        <p className="demo-sidebar__label">SIX STEPS · ABOUT 2 MINUTES</p>

        <nav aria-label="Demo steps" ref={navRef}>
          {DEMO_CHAPTERS.map((item, index) => {
            const IconComponent = item.icon
            const isDone = completed[item.id]
            return (
              <button
                key={item.id}
                className={`${chapterIndex === index ? 'active' : ''} ${isDone ? 'done' : ''}`}
                aria-current={chapterIndex === index ? 'step' : undefined}
                onClick={() => goToChapter(index)}
              >
                <i><IconComponent /></i>
                <div className="btn-label-wrap">
                  <b>{item.label}</b>
                  <small>{isDone ? <IconCheck /> : index + 1}</small>
                </div>
              </button>
            )
          })}
        </nav>

        <div className="demo-sidebar__note">
          <span className="live-pulse" />
          <p>
            <b>This is real encryption</b>
            Your browser does it as you click. Nothing on this page is uploaded.
          </p>
        </div>

        <button className="demo-exit" onClick={() => navigate('/')}>
          ← Exit to Homepage
        </button>
      </aside>

      {/* MAIN VIEWPORT */}
      <main className="demo-main" ref={demoMainRef}>
        {/* TOP STATUS BAR */}
        <header className="demo-topbar">
          <div className="demo-topbar__inner">
            <div className="status-indicator">
              <span className="demo-live">
                <i className={currentChapter.id === 'decrypt' && decryptState === 'corrupted' ? 'danger' : ''} />
                ORACLE RED BULL TELEMETRY VAULT
              </span>
              <span className="status-pill">{liveStatusBadge}</span>
            </div>
            <div className="demo-profile">
              <span className="demo-env-badge">W3C Web Crypto API</span>
              <div className="profile-chip">
                <span>max.verstappen@redbullracing.f1</span>
                <b title="Max Verstappen #1">MV 1</b>
              </div>
            </div>
          </div>
        </header>

        {/* STAGE CONTAINER */}
        <section className="demo-stage" ref={stageRef}>
          <div className="demo-stage__intro">
            <p className="chapter-count">
              STEP {chapterIndex + 1} OF {DEMO_CHAPTERS.length} · {currentChapter.term}
            </p>
            <h1>{currentChapter.title}</h1>
            <p className="chapter-summary">{currentChapter.summary}</p>
          </div>

          {/* WHAT TO DO NOW */}
          <div className={`demo-guide ${guide.done ? 'is-done' : ''}`}>
            <span className="demo-guide__mark" aria-hidden="true">
              {guide.done ? <IconCheck /> : '→'}
            </span>
            <div className="demo-guide__text" role="status">
              <b>{guide.title}</b>
              <span>{guide.text}</span>
            </div>
            <div className="demo-guide__actions">
              {guide.action && (
                <Button
                  variant={guide.action.secondary ? 'secondary' : 'primary'}
                  disabled={guide.action.busy}
                  onClick={guideActions[guide.action.id]}
                >
                  {guide.action.label}
                </Button>
              )}
              {guide.done && nextChapter && (
                <span className="demo-guide__next">
                  <Button onClick={() => goToChapter(chapterIndex + 1)}>Next step →</Button>
                </span>
              )}
            </div>
          </div>

          {/* STEP 1: KEYS */}
          {chapterIndex === 0 && (
            <div className="demo-grid-panel">
              <div className="demo-card config-box">
                <div className="card-header">
                  <h3>Your password</h3>
                  <span className="badge-tag">PBKDF2-SHA256</span>
                </div>
                <div className="input-group">
                  <label htmlFor="demo-password">Type any password. It never leaves this computer.</label>
                  <input
                    id="demo-password"
                    type="text"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && triggerDerivation()}
                    className="mono-input"
                  />
                </div>

                <div className="input-group">
                  <div className="slider-label">
                    <label htmlFor="demo-rounds">How slow to make guessing</label>
                    <b>{iterations.toLocaleString()} rounds</b>
                  </div>
                  <input
                    id="demo-rounds"
                    type="range"
                    min="100000"
                    max="600000"
                    step="50000"
                    value={iterations}
                    onChange={(e) => setIterations(Number(e.target.value))}
                  />
                  <small className="field-note">
                    Each round is extra work for anyone guessing passwords. The real app uses 600,000.
                  </small>
                </div>

                <div className="plain-note">
                  Picture one master key cut into two different keys. One opens the front door (signing in).
                  The other opens your safe (your files). Holding the first tells nobody anything about
                  the second.
                </div>
              </div>

              <div className="demo-card visual-split-box">
                <div className="card-header">
                  <h3>What your password turns into</h3>
                  <span className="badge-tag">HKDF</span>
                </div>

                <div className={`tree-visual ${keysAreCurrent ? '' : 'is-stale'}`}>
                  <div className="tree-node root-node">
                    <span className="node-tag">YOUR PASSWORD</span>
                    <code>{password ? `"${password}"` : '""'}</code>
                  </div>
                  <div className="tree-branch-down">
                    <span>↓ scrambled {iterations.toLocaleString()} times</span>
                  </div>
                  <div className="tree-node mdk-node">
                    <span className="node-tag">MASTER KEY</span>
                    <code>Stays in this tab&apos;s memory</code>
                  </div>
                  <div className="tree-split-arms">
                    <div className="arm arm-left">
                      <div className="arm-label">↓ split: “auth”</div>
                      <div className="tree-node auth-node">
                        <span className="node-tag public">KEY 1 · SIGN-IN PROOF</span>
                        <code>{keys ? `${keys.authProofB64.slice(0, 16)}…` : 'Working…'}</code>
                        <small>✓ Sent to the server to sign you in</small>
                        <small>✗ Cannot open any file</small>
                      </div>
                    </div>
                    <div className="arm arm-right">
                      <div className="arm-label">↓ split: “wrap”</div>
                      <div className="tree-node wrap-node">
                        <span className="node-tag secret">KEY 2 · LOCKING KEY</span>
                        <code>{keys && !keys.wrapKeyExtractable ? 'Hidden, cannot be copied out' : 'Working…'}</code>
                        <small>✓ Unlocks your private key</small>
                        <small>✗ Never leaves your computer</small>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="security-guarantee-note">
                  Someone who steals the server&apos;s data cannot work backwards from the sign-in proof to
                  your locking key. Their only route is guessing your password.
                </div>
              </div>
            </div>
          )}

          {/* STEP 2: ENCRYPTION */}
          {chapterIndex === 1 && (
            <div className="demo-grid-panel">
              <div className="demo-card config-box">
                <div className="card-header">
                  <h3>Pick a file</h3>
                  <span className="badge-tag">AES-256-GCM</span>
                </div>

                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={handleCustomFileUpload}
                  style={{ display: 'none' }}
                />
                <button
                  type="button"
                  className="custom-upload-zone"
                  disabled={working}
                  onClick={() => fileInputRef.current?.click()}
                >
                  <IconUpload className="upload-icon-large" />
                  <span>
                    <b>{customFile ? `Your file: ${customFile.name}` : 'Use a file from your computer'}</b>
                    <small>It is locked right here in your browser. Nothing is uploaded.</small>
                  </span>
                </button>

                <div className="doc-selector-label">Or use a sample file:</div>
                <div className="doc-selector-list">
                  {PRESET_DOCS.map((doc) => (
                    <button
                      key={doc.id}
                      className={`doc-item ${activeDoc.id === doc.id ? 'selected' : ''}`}
                      disabled={working}
                      onClick={() => activeDoc.id !== doc.id && selectDoc(doc)}
                    >
                      <span className="doc-icon"><IconFile /></span>
                      <div className="doc-meta">
                        <b title={doc.name}>{doc.name}</b>
                        <small>Sample text file</small>
                      </div>
                      {activeDoc.id === doc.id && <span className="doc-check"><IconCheck /></span>}
                    </button>
                  ))}
                </div>

                <div className="doc-selector-label">What “Lock this file” does:</div>
                <div className="pipeline-steps-tracker">
                  {[
                    'Makes a new random key just for this file',
                    'Scrambles the file with that key',
                    'Scrambles the file’s name and size too',
                    'Locks the key so only you can use it',
                  ].map((text, index) => (
                    <div key={text} className={`step-pip ${cryptoResult ? 'active' : ''}`}>
                      <span>{index + 1}</span> {text}
                    </div>
                  ))}
                </div>
              </div>

              <div className="demo-card wire-inspector-box">
                <div className="card-header">
                  <h3>What comes out</h3>
                  <div className="tab-pill-group">
                    <button className={wireTab === 'payload' ? 'active' : ''} onClick={() => setWireTab('payload')}>
                      The File
                    </button>
                    <button className={wireTab === 'metadata' ? 'active' : ''} onClick={() => setWireTab('metadata')}>
                      Its Name
                    </button>
                    <button className={wireTab === 'envelope' ? 'active' : ''} onClick={() => setWireTab('envelope')}>
                      Its Key
                    </button>
                  </div>
                </div>

                {wireTab === 'payload' && (
                  <div className="wire-content">
                    <div className="wire-field">
                      <span className="w-label">Before: anyone could read it</span>
                      <pre className="json-block">
                        {cryptoResult
                          ? cryptoResult.plainPreview ?? '(Not a text file, so there are no words to show.)'
                          : activeDoc.isCustom ? activeDoc.name : sampleText(activeDoc.name)}
                      </pre>
                    </div>
                    <div className="wire-field">
                      <span className="w-label">After: what leaves your computer</span>
                      {cryptoResult ? (
                        <pre className="hex-block">
                          {`${cryptoResult.hexPreview} …\n(${cryptoResult.ciphertext.byteLength.toLocaleString()} bytes of scrambled data)`}
                        </pre>
                      ) : (
                        <p className="wire-empty">Nothing yet. Press “Lock this file”.</p>
                      )}
                    </div>
                  </div>
                )}

                {wireTab === 'metadata' && (
                  <div className="wire-content">
                    <div className="wire-field">
                      <span className="w-label">Before: only your browser sees this</span>
                      <pre className="json-block">{JSON.stringify({ filename: activeDoc.name, mimeType: activeDoc.mime, sizeBytes: plainSize }, null, 2)}</pre>
                    </div>
                    <div className="wire-field">
                      <span className="w-label">After: what the server stores</span>
                      {cryptoResult ? (
                        <pre className="hex-block">{`${cryptoResult.encryptedMetadataB64.substring(0, 140)}…`}</pre>
                      ) : (
                        <p className="wire-empty">Nothing yet. Press “Lock this file”.</p>
                      )}
                    </div>
                  </div>
                )}

                {wireTab === 'envelope' && (
                  <div className="wire-content">
                    <div className="wire-field">
                      <span className="w-label">Your public key (safe for anyone to see)</span>
                      <code className="w-val mono">{userPublicKeyB64 ? `${userPublicKeyB64.substring(0, 48)}…` : 'Making it…'}</code>
                    </div>
                    <div className="wire-field">
                      <span className="w-label">How the file key is locked</span>
                      <code className="w-val">RSA-OAEP (3072-bit, SHA-256)</code>
                    </div>
                    <div className="wire-field">
                      <span className="w-label">The locked file key, sent to the server</span>
                      {cryptoResult ? (
                        <pre className="hex-block">{`${cryptoResult.wrappedKeyB64.substring(0, 160)}…`}</pre>
                      ) : (
                        <p className="wire-empty">Nothing yet. Press “Lock this file”.</p>
                      )}
                    </div>
                    <div className="wire-field">
                      <span className="w-label">Can the server use this key?</span>
                      <span className="tag-zero">No. Only your private key can open it.</span>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* STEP 3: STORAGE */}
          {chapterIndex === 2 && (
            <div className="demo-grid-panel storage-journey-panel">
              <div className="demo-card journey-card">
                <div className="card-header">
                  <h3>The file&apos;s journey</h3>
                  <span className="badge-tag">Zero Plaintext Trail</span>
                </div>

                <div className="journey-pipeline">
                  <div className="journey-node">
                    <div className="journey-icon-wrap client"><IconKey /></div>
                    <div className="journey-details">
                      <div className="journey-title">
                        <b>1. Your browser</b>
                        <code>window.crypto.subtle</code>
                      </div>
                      <p>
                        <code>{activeDoc.name}</code> is locked here, along with its name and size.
                      </p>
                      <span className="journey-badge safe">Readable only here</span>
                    </div>
                  </div>

                  <div className="journey-node">
                    <div className="journey-icon-wrap network"><IconUpload /></div>
                    <div className="journey-details">
                      <div className="journey-title">
                        <b>2. On the way</b>
                        <code>POST /api/files/upload</code>
                      </div>
                      <p>
                        Three things are sent: the scrambled file, its scrambled name and the locked key.
                      </p>
                      <span className="journey-badge wire">Scrambled in transit</span>
                    </div>
                  </div>

                  <div className="journey-node">
                    <div className="journey-icon-wrap server"><IconServer /></div>
                    <div className="journey-details">
                      <div className="journey-title">
                        <b>3. The server</b>
                        <code>backend-integration/app/routers/files.py</code>
                      </div>
                      <p>
                        It checks you are signed in, then files the upload under a random name
                        like <code>{cryptoResult?.storageName ?? '…'}</code>.
                      </p>
                      <span className="journey-badge blind">Server has no key</span>
                    </div>
                  </div>

                  <div className="journey-node">
                    <div className="journey-icon-wrap disk"><IconFile /></div>
                    <div className="journey-details">
                      <div className="journey-title">
                        <b>4. The server&apos;s disk</b>
                        <code>backend-integration/uploads/{cryptoResult?.storageName ?? '<id>.enc'}</code>
                      </div>
                      <p>
                        Only scrambled bytes are saved. An administrator who opens this file sees gibberish.
                      </p>
                      <span className="journey-badge disk-badge">Scrambled on disk</span>
                    </div>
                  </div>

                  <div className="journey-node">
                    <div className="journey-icon-wrap db"><IconDatabase /></div>
                    <div className="journey-details">
                      <div className="journey-title">
                        <b>5. The database</b>
                        <code>backend-integration/vaultline.db</code>
                      </div>
                      <p>It records where the file is, with the name and key still locked:</p>
                      <div className="db-record-preview">
                        <div className="db-row"><span>table:</span> <code>files</code></div>
                        <div className="db-row"><span>ciphertext_path:</span> <code>{cryptoResult ? `uploads/${cryptoResult.storageName}` : '…'}</code></div>
                        <div className="db-row"><span>encrypted_metadata:</span> <code>{cryptoResult ? `${cryptoResult.encryptedMetadataB64.substring(0, 36)}…` : '…'}</code></div>
                        <div className="db-row"><span>wrapped_key:</span> <code>{cryptoResult ? `${cryptoResult.wrappedKeyB64.substring(0, 36)}…` : '…'}</code></div>
                      </div>
                      <span className="journey-badge db-badge">Nothing readable stored</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* STEP 4: SHARING */}
          {chapterIndex === 3 && (
            <div className="demo-grid-panel">
              <div className="demo-card config-box">
                <div className="card-header">
                  <h3>Who should get it?</h3>
                  <span className="badge-tag">Zero-Copy Key Wrap</span>
                </div>

                <div className="recipient-selector-list">
                  {RECIPIENTS.map((rec, idx) => (
                    <button
                      key={rec.email}
                      className={`recipient-item ${recipientIndex === idx ? 'selected' : ''}`}
                      disabled={working}
                      onClick={() => {
                        setRecipientIndex(idx)
                        setSharingStatus(shares[rec.email] ? 'shared' : 'idle')
                        setProblem('')
                      }}
                    >
                      <div className="avatar-circ">{rec.name.split(' ').slice(0, 2).map(n => n[0]).join('')}</div>
                      <div className="rec-info">
                        <b>{rec.name}</b>
                        <small>{rec.email} • {rec.role}</small>
                        {shares[rec.email] && (
                          <span className="fp-code">✓ Has access · Key ID {shares[rec.email].fingerprint}</span>
                        )}
                      </div>
                      {recipientIndex === idx && <span className="doc-check"><IconCheck /></span>}
                    </button>
                  ))}
                </div>

                <div className="share-metric-card">
                  <div className="metric-row">
                    <span>File being shared</span>
                    <b>{activeDoc.name} ({formatSize(plainSize)})</b>
                  </div>
                  <div className="metric-row">
                    <span>How much of the file is sent again</span>
                    <b className="green-highlight">Nothing (0 bytes)</b>
                  </div>
                  <div className="metric-row">
                    <span>What is sent instead</span>
                    <b>A locked copy of the key (384 bytes)</b>
                  </div>
                </div>
              </div>

              <div className="demo-card visual-share-box">
                <div className="card-header">
                  <h3>How it travels</h3>
                  <span className="badge-tag">Envelope Encryption</span>
                </div>

                <div className="share-network-stage">
                  <div className="actor-node owner">
                    <div className="actor-badge">YOU</div>
                    <b>Max Verstappen</b>
                    <small>Locks the file key for your teammate</small>
                  </div>

                  <div className="network-flow-channel">
                    <div className={`flow-packet ${sharingStatus}`}>
                      <IconKey />
                      <span>{shares[currentRecipient.email] ? '✓ Key delivered' : 'Locked key'}</span>
                    </div>
                    <div className="channel-desc">
                      <span className="channel-relay-label">Server only passes it on</span>
                      <code>POST /api/<wbr />sharing/<wbr />share</code>
                    </div>
                  </div>

                  <div className="actor-node recipient">
                    <div className="actor-badge">TEAMMATE</div>
                    <b>{currentRecipient.name}</b>
                    <small>Opens it with their own private key</small>
                  </div>
                </div>

                <div className="sharing-guarantees-grid">
                  <div className="guarantee-cell">
                    <b>The server never sees the real key.</b> Your browser locks it with {currentRecipient.short}&apos;s
                    public key before anything is sent.
                  </div>
                  <div className="guarantee-cell">
                    <b>Changed your mind?</b> Remove their access and they can no longer download the file.
                    Nothing needs to be uploaded again.
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* STEP 5: OPENING AND TAMPERING */}
          {chapterIndex === 4 && (
            <div className="demo-grid-panel">
              <div className="demo-card config-box">
                <div className="card-header">
                  <h3>The test</h3>
                  <span className="badge-tag">GCM Tag Check</span>
                </div>

                <div className="tamper-toggle-box">
                  <div className="tamper-info">
                    <b>Damage the file first</b>
                    <p>
                      Changes one byte before opening, the way a hacker or a faulty disk might.
                    </p>
                  </div>
                  <label className="switch-control">
                    <input
                      type="checkbox"
                      aria-label="Damage the file first"
                      checked={tamperMode}
                      disabled={working}
                      onChange={(e) => {
                        setTamperMode(e.target.checked)
                        setDecryptState('idle')
                      }}
                    />
                    <span className="switch-slider" />
                  </label>
                </div>

                <div className="tamper-status-banner">
                  {tamperMode ? (
                    <div className="banner danger">
                      <b>Damage is ON.</b> One byte of the locked file will be changed.
                    </div>
                  ) : (
                    <div className="banner safe">
                      <b>Damage is OFF.</b> The locked file is exactly as you saved it.
                    </div>
                  )}
                </div>

                <div className="plain-note">
                  Every locked file carries a seal, like the one on a medicine bottle. If anything inside
                  changes, the seal no longer matches.
                </div>
              </div>

              <div className="demo-card attack-result-box">
                <div className="card-header">
                  <h3>What happens</h3>
                  <span className="badge-tag">128-bit Galois Tag</span>
                </div>

                {decryptState === 'idle' && (
                  <div className="decrypt-idle-state">
                    <span className="idle-icon"><IconKey /></span>
                    <b>Nothing opened yet</b>
                    <p>The result will appear here.</p>
                  </div>
                )}

                {decryptState === 'decrypting' && (
                  <div className="decrypt-running-state">
                    <div className="spinner" />
                    <b>Opening the file…</b>
                  </div>
                )}

                {decryptState === 'success' && decryptedInfo && (
                  <div className="decrypt-success-state">
                    <div className="success-icon"><IconCheck /></div>
                    <h3>Opened. It is exactly what you locked.</h3>
                    <div className="success-details">
                      <div>
                        <span>SEAL CHECK:</span>
                        <code className="mono">✓ Passed, nothing was changed</code>
                      </div>
                      <div>
                        <span>FILE NAME:</span>
                        <b>{decryptedInfo.filename}</b>
                      </div>
                      <div>
                        <span>SIZE:</span>
                        <b>{decryptedInfo.sizeBytes.toLocaleString()} bytes</b>
                      </div>
                      <div>
                        <span>WHAT IS INSIDE:</span>
                        <pre className="plaintext-preview-box">
                          {decryptedInfo.previewText ?? '(Not a text file, so there are no words to show.)'}
                        </pre>
                      </div>
                    </div>
                    <small className="audit-subtext">
                      This readable copy exists only in this browser tab.
                    </small>
                  </div>
                )}

                {decryptState === 'corrupted' && (
                  <div className="decrypt-failure-state">
                    <div className="failure-icon"><IconAlert /></div>
                    <h3>Blocked. The file was changed.</h3>
                    <p className="failure-explanation">
                      The seal did not match, so your browser refused to open it. You never get a damaged
                      or secretly altered file.
                    </p>
                    <span className="w-label">The browser&apos;s own error message</span>
                    <pre className="error-stack">{errorMessage}</pre>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* STEP 6: AUDIT */}
          {chapterIndex === 5 && (
            <div className="demo-grid-panel audit-layout">
              <div className="demo-card full-audit-card">
                <div className="card-header">
                  <div className="audit-nav-tabs">
                    <button className={auditTab === 'ram' ? 'active' : ''} onClick={() => setAuditTab('ram')}>
                      In Your Browser
                    </button>
                    <button className={auditTab === 'disk' ? 'active' : ''} onClick={() => setAuditTab('disk')}>
                      On the Server
                    </button>
                    <button className={auditTab === 'threats' ? 'active' : ''} onClick={() => setAuditTab('threats')}>
                      Attacks Blocked
                    </button>
                  </div>
                  <span className="badge-tag">Academic Release 2026</span>
                </div>

                {auditTab === 'ram' && (
                  <div className="audit-table-wrap">
                    <table className="audit-table">
                      <thead>
                        <tr>
                          <th>Secret</th>
                          <th>Where it is</th>
                          <th>How long it lasts</th>
                          <th>Status</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr>
                          <td><strong>Your private key</strong></td>
                          <td>Browser memory (<code>AuthContext</code>)</td>
                          <td>Wiped when you close the tab or sign out</td>
                          <td><span className="pill green">Memory only</span></td>
                        </tr>
                        <tr>
                          <td><strong>The key for each file</strong></td>
                          <td>Browser memory, during upload or download</td>
                          <td>Thrown away once the file is locked or opened</td>
                          <td><span className="pill green">Short-lived</span></td>
                        </tr>
                        <tr>
                          <td><strong>Your password</strong></td>
                          <td>The sign-in form</td>
                          <td>Used to make your keys, then dropped</td>
                          <td><span className="pill green">Never sent</span></td>
                        </tr>
                        <tr>
                          <td><strong>The readable file</strong></td>
                          <td>Browser memory</td>
                          <td>Released once your download starts</td>
                          <td><span className="pill green">Never on the server</span></td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                )}

                {auditTab === 'disk' && (
                  <div className="audit-table-wrap">
                    <table className="audit-table">
                      <thead>
                        <tr>
                          <th>What the server keeps</th>
                          <th>What it really is</th>
                          <th>Can an administrator read it?</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr>
                          <td><code>users.hashed_auth_proof</code></td>
                          <td>A one-way fingerprint of your sign-in proof (Argon2id)</td>
                          <td><span className="pill red">No, it cannot be reversed</span></td>
                        </tr>
                        <tr>
                          <td><code>users.wrapped_private_key</code></td>
                          <td>Your private key, locked with your locking key</td>
                          <td><span className="pill red">No, needs your password</span></td>
                        </tr>
                        <tr>
                          <td><code>files.encrypted_metadata</code></td>
                          <td>Your file&apos;s name and size, scrambled</td>
                          <td><span className="pill red">No, name is unreadable</span></td>
                        </tr>
                        <tr>
                          <td><code>backend-integration/uploads/*.enc</code></td>
                          <td>Your file, scrambled</td>
                          <td><span className="pill red">No, server has no key</span></td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                )}

                {auditTab === 'threats' && (
                  <div className="audit-table-wrap">
                    <table className="audit-table">
                      <thead>
                        <tr>
                          <th>Threat (STRIDE)</th>
                          <th>For example</th>
                          <th>How Vaultline stops it</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr>
                          <td><strong>Spoofing</strong></td>
                          <td>Someone pretends to be you</td>
                          <td>Your sign-in proof is checked (Argon2id) and sessions are signed and expire</td>
                        </tr>
                        <tr>
                          <td><strong>Tampering</strong></td>
                          <td>Someone changes your file on the way or on the server</td>
                          <td>The seal (AES-GCM tag) stops matching and the file is refused</td>
                        </tr>
                        <tr>
                          <td><strong>Information Disclosure</strong></td>
                          <td>The server is hacked or searched</td>
                          <td>Files are locked before they arrive, and the server has no key</td>
                        </tr>
                        <tr>
                          <td><strong>Elevation of Privilege</strong></td>
                          <td>Someone reaches a file that was not shared with them</td>
                          <td>The server checks permission, and only invited people have a locked key</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </div>
          )}
        </section>

        {/* BOTTOM CONTROLLER */}
        <footer className="demo-controls">
          <div className="demo-controls__inner">
            <div className="chapter-pips">
              {DEMO_CHAPTERS.map((c, idx) => (
                <button
                  key={c.id}
                  aria-label={`Go to step ${idx + 1}: ${c.label}`}
                  className={`${chapterIndex === idx ? 'active' : ''} ${completed[c.id] ? 'done' : ''}`}
                  onClick={() => goToChapter(idx)}
                >
                  <span>{idx + 1}</span>
                </button>
              ))}
            </div>

            <div className="nav-action-wrap">
              {chapterIndex > 0 && (
                <Button variant="secondary" onClick={() => goToChapter(chapterIndex - 1)}>
                  ← Back
                </Button>
              )}
              <span className={`next-wrap ${guide.done ? 'is-ready' : ''}`}>
                {nextChapter ? (
                  <Button variant={guide.done ? 'primary' : 'secondary'} onClick={() => goToChapter(chapterIndex + 1)}>
                    Next: {nextChapter.label} →
                  </Button>
                ) : (
                  <Button onClick={() => navigate('/register')}>
                    Create your own vault →
                  </Button>
                )}
              </span>
            </div>
          </div>
        </footer>
      </main>
    </div>
  )
}

export default ProductDemoPage
