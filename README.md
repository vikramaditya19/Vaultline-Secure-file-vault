# Vaultline

An encrypted file vault. Files are encrypted in the browser before upload, and sharing works by wrapping each file's key for the recipient. The server stores ciphertext and wrapped keys.

React 18 and the Web Crypto API on the front, FastAPI and SQLAlchemy on the back.

## What it does

- **Encrypts before upload.** Each file gets its own AES-256-GCM key. Names and MIME types are encrypted too.
- **Never receives the password.** The browser derives a login proof and a separate key-wrapping key (PBKDF2, then HKDF). The server stores an Argon2id hash of the proof.
- **Shares without re-uploading.** The file key is wrapped with the recipient's RSA-OAEP public key.
- **Checks recipient keys.** The share window shows a key fingerprint and warns if it changed since last time.
- **Revokes properly.** Revoking can also re-encrypt the file under a new key for everyone who keeps access.
- **Changes passwords without touching files.** Only the private key is re-encrypted.
- **Keeps an activity log** of sign-ins, failed attempts, uploads, downloads and sharing.
- **Locks itself** after 15 minutes without input, and rate limits the sign-in routes.

## Run it

You need Node 22.13 or newer and Python 3.10 or newer. SQLite is the default, so there is no database to set up.

Backend, from `backend-integration/`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000 --reload
```

Frontend, from the project root in a second terminal:

```powershell
npm install
npm run dev
```

Open <http://localhost:5173>. A walkthrough of the cryptography that needs no backend is at <http://localhost:5173/demo>. API docs are at <http://127.0.0.1:8000/docs>.

The walkthrough is also online at <https://vaultline-secure-file-vault.vercel.app/demo>. Accounts need a local run, because the server is not hosted there.

## Test it

```powershell
npm run verify                                   # lint, unit tests, build
cd backend-integration; python -m pytest tests   # API tests
```

## Layout

```text
src/                    React app
  crypto/               every encryption and key operation
  services/             API calls and key pinning
  pages/, components/   interface
backend-integration/
  app/                  FastAPI routes, models, security helpers
  alembic/              database migrations
  tests/                API tests
docs/                   documentation
journals/               engineering journals
scripts/                project report generator
```

## Documentation

| Document | Contents |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | Components, key flows, data model |
| [Security](docs/SECURITY.md) | Threat model and what is not protected |
| [API reference](docs/API_REFERENCE.md) | Every endpoint |
| [Testing](docs/TESTING.md) | What the tests cover and what they don't |
| [Demo guide](docs/DEMO_GUIDE.md) | Presentation script |
| [Deployment](docs/DEPLOYMENT.md) | Configuration and production notes |
| [Changelog](CHANGELOG.md) | What changed and when |
| [Project report](output/pdf/Vaultline_EndSem_Report.pdf) | End-semester report |

## Limits worth knowing

The server delivers the web app, so a server that serves altered JavaScript can defeat the encryption. There is also no sender signature on files, no password recovery, and files are limited to 100 MB. The full list is in [Security](docs/SECURITY.md#what-is-not-protected).

## Team

| Name | Roll number | Focus |
|---|---|---|
| Ishjaap Singh | 1024030327 | Integration, authentication, interface, demo, tests, documentation |
| Vikramaditya | 1024030315 | Frontend core, browser-side encryption, unit tests, layout fixes |
| Sukhansh Mittal | 1024030318 | Backend foundation, database models and migrations |

Journals: [combined](journals/COMBINED_TEAM_JOURNAL.md).

[MIT License](LICENSE)
