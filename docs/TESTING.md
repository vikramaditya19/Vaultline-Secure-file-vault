# Testing

## Run

```powershell
npm run verify
```

```powershell
cd backend-integration; .\.venv\Scripts\python -m pytest tests -q
```

`npm run verify` runs ESLint, the Vitest suite and a production build. GitHub Actions runs both suites on every push and pull request (`.github/workflows/ci.yml`).

## Frontend (Vitest)

| File | Covers |
|---|---|
| `crypto/crypto.test.js` | Same password and salt give the same proof; private key wrap and recovery; local public key; non-extractable session key; file encryption and sharing; tampered ciphertext rejected |
| `crypto/cryptoUtils.test.js` | Random salts and IVs, IV packing, Base64 and text conversion |
| `crypto/keyManagement.test.js` | Keypair generation, public key export and import; wrong or truncated wrapped key rejected |
| `crypto/passwordChange.test.js` | New password opens the same keypair, old one does not; wrong current password |
| `crypto/rotation.test.js` | Owner and remaining reader decrypt after re-encryption; old key fails |
| `services/keyPins.test.js` | Fingerprint format; new, matching and changed keys; unusable storage |
| `services/fileService.test.js` | Uploads stay multipart |
| `api/client.test.js` | Expired token locks the vault; failed sign-in does not |
| `utils/idleTimer.test.js` | Lock after inactivity, reset on input, lock after sleep |
| `utils/activity.test.js` | Activity sentences |
| `utils/formatters.test.js` | Sizes, dates, relative times, initials, file extensions |
| `utils/validators.test.js` | Email and password rules |
| `demo/demoCrypto.test.js` | The demo page's derivation, sharing and tamper steps, and the homepage sample |
| `demo/demoGuide.test.js` | What the demo asks the visitor to do next, and file previews |

## Backend (pytest)

`tests/test_api.py` runs against a temporary SQLite database.

- Salt persistence, repeated and mixed-case sign-in, wrong proof
- Production refuses weak signing keys
- Upload, list, download, delete, and UTC timestamps
- Oversized uploads are refused early, and a rejected file leaves nothing behind
- Share, shared-with-me, owner-only routes, revoke
- Re-encryption: revoked user blocked, others receive the new envelope, incomplete or duplicated lists rejected
- Rate limiting and the sliding window
- Tokens stop working when the password changes or the account is gone
- Password change
- Activity feed visibility
- Hashes created by the earlier password library still verify

## Not covered

- No automated browser tests. Check the interface by following the [demo guide](DEMO_GUIDE.md).
- PostgreSQL is not tested; the suite uses SQLite.
- No load testing.

## Before submitting

1. Both suites pass.
2. `npm audit` and `pip check` are clean.
3. Run the live demo once from an empty database.
4. Repeat the system tests in `docs/report/system-tests.json` if behaviour changed, then run `python scripts/build_project_report.py` (Windows with Microsoft Word).
