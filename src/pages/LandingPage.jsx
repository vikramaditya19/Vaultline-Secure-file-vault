import { Link, useNavigate } from 'react-router-dom'
import { Button } from '../components/common/Button'
import { VaultlineLogo } from '../components/common/VaultlineLogo'
import './LandingPage.css'

const FEATURES = [
  {
    title: 'Encrypted before upload',
    text: 'Files and their names are encrypted in your browser. The server stores only ciphertext.',
  },
  {
    title: 'Your password stays with you',
    text: 'The server receives a login proof. The key that unlocks your files never leaves the browser.',
  },
  {
    title: 'Share with a key check',
    text: 'Compare the recipient’s key fingerprint, grant access, and revoke it later.',
  },
]

export function LandingPage() {
  const navigate = useNavigate()

  return (
    <div className="landing">
      <header className="landing__nav">
        <Link to="/" className="landing__brand">
          <VaultlineLogo size={30} />
          <span>Vaultline</span>
        </Link>
        <Button variant="secondary" size="sm" onClick={() => navigate('/login')}>
          Sign in
        </Button>
      </header>

      <main className="landing__main">
        <h1>
          Store files in the cloud.
          <em> Keep the keys yourself.</em>
        </h1>
        <p className="landing__lead">An encrypted file vault where encryption happens in your browser.</p>

        <div className="landing__actions">
          <Button onClick={() => navigate('/register')}>Create account</Button>
          <Button variant="secondary" onClick={() => navigate('/demo')}>
            See how it works
          </Button>
        </div>

        <ul className="landing__features">
          {FEATURES.map((feature) => (
            <li key={feature.title}>
              <h2>{feature.title}</h2>
              <p>{feature.text}</p>
            </li>
          ))}
        </ul>
      </main>

      <footer className="landing__footer">Ishjaap Singh · Vikramaditya · Sukhansh Mittal · MIT License</footer>
    </div>
  )
}

export default LandingPage
