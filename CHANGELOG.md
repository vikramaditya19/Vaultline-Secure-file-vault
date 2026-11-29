# Changelog

This changelog records meaningful product and security changes. Historical implementation notes are preserved in the [combined team journal](journals/COMBINED_TEAM_JOURNAL.md).

## 2026-11-30 — Presentation polish

- The live site opens `/demo` and other pages directly instead of showing "Page not found".
- Project report restyled with a colour for each phase, including its diagrams.
- Added the end-semester engineering log.

## 2026-11-29 — End-semester release

### Added

- Key fingerprints in the share window and Settings, with a warning when a recipient's key changes.
- Revocation that re-encrypts the file under a new key.
- Password change that re-encrypts only the private key.
- Activity log for sign-ins, failed attempts, uploads, downloads and sharing.
- Automatic lock after 15 minutes without input.
- Confirmation before deleting a file.
- GitHub Actions workflow running both test suites.

### Interface

- Layout fixes for phones, tablets and short laptop screens: navigation, file lists, share list, demo header, tabs and scrolling.
- The homepage uses plain wording, follows its navigation order and switches to the server's view once a sample is locked.
- The demo now guides first-time visitors: plain wording, one clear action per step, progress ticks, and no step that depends on remembering to finish an earlier one.
- The landing page sandbox and the demo's key derivation and sharing, previously simulated, now run real cryptography.

### Report

- Project report rebuilt to the UCS503 end-semester format, with diagrams, screenshots and test records.

### Fixed

- Upload wrapped the owner's file key with a public key fetched from the server, so a dishonest server could substitute its own.
- Sign-out kept the keys in memory if the server call failed.
- Upload times were off by the local UTC offset.
- Sharing downloaded the whole file to read its key envelope.
- Retrying a failed file page reloaded the app and signed the user out.
- Overlapping and clipped layouts on narrow and 1440p screens.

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

## 2026-09-15 — Client tests and journals

### Added

- Unit tests for the encryption helpers, key management, file encryption and sharing.
- Unit tests for the formatting and validation utilities.
- Vikramaditya's week 3-4 journal and incident post-mortems.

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
