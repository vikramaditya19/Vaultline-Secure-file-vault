# Security

## Goal

Someone who reads the database and the upload folder should learn nothing about file contents or names, and should not be able to sign in as a user without guessing their password.

## What the server stores

| Stored | Readable by the server |
|---|---|
| Email addresses | Yes |
| Argon2id hash of the auth proof | Hash only |
| PBKDF2 salt, RSA public key | Yes (not secret) |
| Private key | No, encrypted with the wrap key |
| File content, name, MIME type | No |
| File keys | No, wrapped with RSA |
| File size, timestamps, who shares with whom, activity log | Yes |

## Cryptography

| Purpose | Algorithm |
|---|---|
| Password stretching | PBKDF2-HMAC-SHA-256, 600,000 iterations, 16-byte random salt |
| Key separation | HKDF-SHA-256 with distinct labels for the auth proof and wrap key |
| File content and metadata | AES-256-GCM, fresh 96-bit IV for each |
| Private key at rest | AES-256-GCM under the wrap key |
| File key envelopes | RSA-OAEP, 3072-bit, SHA-256 |
| Server-side proof hashing | Argon2id |
| Access tokens | JWT signed with HS256, 24 hours |

## Threats and controls (STRIDE)

| Threat | Control | What remains |
|---|---|---|
| **Spoofing** | Argon2id verification, signed tokens, rate limits on sign-in routes | A stolen token works until it expires or the password changes |
| **Tampering** | GCM rejects modified ciphertext and metadata | The server can delete files or serve a different file (see below) |
| **Repudiation** | Activity log of sign-ins, file and sharing events | The server controls the log |
| **Information disclosure** | Encryption in the browser, key fingerprints with pinning | Sizes, timing and the sharing graph are visible |
| **Denial of service** | 100 MB upload limit, early refusal by declared length, per-process rate limits on sign-in | A request with no declared length is buffered to a temporary file before rejection (cap body size at the proxy). No limit on upload or download frequency, no storage quota |
| **Elevation of privilege** | Ownership and share checks in one module; unknown and forbidden files both give 404 on reads | Relies on the server being honest |

## Controls added to the session

- The private key is non-extractable once unlocked.
- The vault locks after 15 minutes without input.
- A rejected token locks the vault.
- Sign-out drops the keys even if the server cannot be reached.
- Changing the password invalidates earlier tokens.

## Key substitution

A server that returns its own public key for a recipient could read what is shared with them. Two things limit this:

1. The share window shows the fingerprint of the key about to be used, and each user sees their own on the Settings page. Comparing them over another channel detects substitution.
2. The browser remembers the fingerprint after the first share and blocks sharing if it changes until the user confirms.

Pins are stored per browser. On first use, or on a new device, the user is trusting the server unless they compare fingerprints. The owner's own envelope is not affected: it uses a public key derived from their private key.

## What is not protected

- **Altered application code.** The server delivers the JavaScript. A malicious or compromised host can ship code that captures passwords. This is the main limit of any browser-based encryption.
- **Forged files.** Files are not signed. Anyone who knows your public key, including the server, could create a file that decrypts for you.
- **Ciphertext is not bound to a file ID**, so the server could swap one of your files for another.
- **Saved copies.** Revoking, even with re-encryption, cannot remove a file someone already downloaded.
- **Old private key copies.** A password change keeps the same RSA pair. Someone who already has the old encrypted key and old password still has the private key.
- **Account discovery.** Registration, salt lookup and key lookup reveal whether an email has an account. Rate limits only slow this down.
- **Logout is local.** The token stays valid on the server until it expires.
- **Weak passwords.** A database thief can guess passwords offline, slowed by PBKDF2 and Argon2id.
- **No recovery.** A forgotten password means the files are lost.
- **No independent review.** This is a student project.

## Before any public deployment

- [ ] Serve over HTTPS with HSTS
- [ ] Set `ENVIRONMENT=production` and a unique `SECRET_KEY`
- [ ] Restrict `CORS_ORIGINS`
- [ ] Add a Content Security Policy
- [ ] Move rate limiting to a shared store and configure proxy headers so client addresses are real
- [ ] Add storage quotas
- [ ] Move to PostgreSQL and object storage with backups
