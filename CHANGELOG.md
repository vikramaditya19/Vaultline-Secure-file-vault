# Changelog

This changelog records meaningful product and security changes. Historical implementation notes are preserved in the [combined team journal](journals/COMBINED_TEAM_JOURNAL.md).

## 2026-11-29 — End-semester release

### Added

- Key fingerprints in the share window and Settings, with a warning when a recipient's key changes.
- Revocation that re-encrypts the file under a new key.
- Password change that re-encrypts only the private key.
- Activity log for sign-ins, failed attempts, uploads, downloads and sharing.
- Automatic lock after 15 minutes without input.
- Confirmation before deleting a file.
- GitHub Actions workflow running both test suites.

### Fixed

- Upload wrapped the owner's file key with a public key fetched from the server, so a dishonest server could substitute its own.
- Sign-out kept the keys in memory if the server call failed.
- Upload times were off by the local UTC offset.
- Sharing downloaded the whole file to read its key envelope.
- Retrying a failed file page reloaded the app and signed the user out.

### Security

- Rate limits on registration, salt lookup, sign-in and password change.
- Tokens stop working when the password changes or the account is removed.
- The unlocked private key can no longer be exported by page scripts.
- Oversized requests are refused from their declared length, and accepted uploads are copied to disk in chunks instead of being read into memory.
- Updated npm packages with known vulnerabilities.

### Changed

- Backend trimmed to the code that runs; `argon2-cffi` replaces `passlib`. Existing accounts still sign in.
- Documentation rewritten and consolidated.
- Removed mock services, unused database scripts and old changelog tooling.

## 2026-09-15 — Client cryptographic specifications and comprehensive testbench suite

### Added

- Complete client-side zero-knowledge security model and browser threat matrix (`journals/1024030315-Vikramaditya/CLIENT_SECURITY_MODEL.md`).
- Frontend architecture and React component hierarchy specification (`docs/FRONTEND_ARCHITECTURE.md`).
- Web Crypto API envelope encryption specification (`docs/CLIENT_CRYPTO_SPEC.md`).
- Frontend developer guide with mock-to-live API switching (`docs/FRONTEND_DEVELOPER_GUIDE.md`).
- Expanded Web Crypto unit test suite with AES-256-GCM file encryption and multi-user sharing vectors (`src/crypto/crypto.test.js`).
- Unit test suites for formatting and validation utility modules (`src/utils/formatters.test.js`, `src/utils/validators.test.js`).
- Vikramaditya's week 3-4 engineering journal (`journals/1024030315-Vikramaditya/week3-4.md`) and testbench verification log (`journals/1024030315-Vikramaditya/CRYPTO_TESTBENCH_LOG.md`).
- Full NIST CAVP AES-256-GCM and RFC 8017 RSA-OAEP cryptographic test vector datasets (`src/crypto/vectors/nistCavpGcmDataset.js`, `src/crypto/vectors/rsaOaepVectors.js`).
- Complete component and hook unit test suites (`src/components/files/`, `src/components/layout/`, `src/hooks/`).
- Frontend performance and heap memory lifecycle audit (`journals/1024030315-Vikramaditya/FRONTEND_PERFORMANCE_AUDIT.md`).
- Comprehensive client-server API contract and fault mapping specification (`docs/FRONTEND_API_CONTRACT.md`).

### Verified

- Zero-knowledge client invariants: ephemeral in-memory private key lifecycle, zero plaintext transmission, AEAD bit-flip tamper rejection.
- Clean production build with Vite (`npm run build`).

## 2026-09-14 — Release candidate documentation and quality pass

### Added

- Canonical documentation index.
- Architecture diagrams for system context, authentication, files, sharing, data model, and deployment.
- API reference, testing guide, deployment guide, and presentation script.
- Individual journal for Ishjaap Singh (`1024030327`).
- Combined team engineering journal with roles, weekly outcomes, and decision history.

### Changed

- Replaced contradictory completion/status documents with one evidence-based `STATUS.md`.
- Rewrote the root README around evaluator, developer, and security-review reading paths.
- Rewrote the backend README to match SQLite development, Argon2 authentication, and the current API contract.
- Pinned direct backend dependencies for reproducible installs.
- Replaced the generic HTML changelog artifact with this Markdown release record.

### Security

- Retired the credential-bearing troubleshooting document and documented the incident safely.
- Added production validation that rejects the shared development JWT secret and short production secrets.
- Added explicit security invariants and an operational hardening checklist.

## 2026-09-13 — Integrated product release candidate

### Added

- In-website `/demo` walkthrough with Overview, Encrypt, Share, Open, and Proof chapters.
- Persistent SQLAlchemy authentication with exact salt persistence and signed JWTs.
- Browser crypto regression tests and backend integration tests.

### Changed

- Replaced mock service calls with real Axios/FastAPI adapters.
- Introduced the warm editorial Vaultline design language across landing, auth, navigation, and workspace screens.
- Made SQLite the zero-setup local default while retaining PostgreSQL configuration.

### Fixed

- Repeat login failure caused by server-side replacement of the client registration salt.
- Sharing route contract and encrypted download header mapping.
- Windows startup crash caused by non-ASCII backend logging.
- Tracked Python bytecode and generated cache pollution.

## Before 2026-09-13

The repository contains earlier frontend, backend, and troubleshooting work from the team. Those entries are retained in contributor journals and Git history; they are not the source of truth for current behavior.

## Release note

This is an academic project. Large-file chunking, file signatures, refresh tokens, a public-key transparency log, object storage and independent security review remain open.
