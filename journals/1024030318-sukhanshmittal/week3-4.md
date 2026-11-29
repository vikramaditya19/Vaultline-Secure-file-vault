# Vaultline Backend Integration & Security Automation — Weeks 3–4

**Contributor:** Sukhansh Mittal  
**Roll Number:** 1024030318  
**GitHub:** mittalsukhansh  
**Project:** Vaultline — Secure File Vault

---

## Session Overview

**Primary Focus:**

- Backend authentication troubleshooting.
- Frontend and backend API integration.
- Password input usability improvements.
- Security scanning automation.
- Technical documentation.

**Goal:** Build upon the backend foundation established during Weeks 1–2 and address remaining integration issues.

The authentication follow-up was committed on September 13, 2026, with a later CI security-scanning experiment on November 29, 2026.

---

## 1. Authentication Router Refactoring

### Problem

The frontend authentication service and FastAPI backend were not following the same authentication contract.

Issues included:

- Incorrect login responses.
- Unexpected calls to the real backend instead of the mock service.
- Inconsistent authentication proofs.
- Difficulties isolating database-related authentication issues.

### Implementation

Refactored the authentication router to match the mock service's expected API contracts.

The following endpoints were addressed:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register a new account |
| POST | `/api/auth/fetch-salt` | Retrieve the authentication salt |
| POST | `/api/auth/login` | Authenticate a user |
| POST | `/api/auth/logout` | End the user session |
| POST | `/api/auth/lookup-public-key` | Retrieve a user's public key |

A temporary in-memory implementation was used to isolate authentication issues from database persistence and JWT verification.

### Files Modified

- `backend-integration/app/routers/auth.py`

### Limitations

- Accounts were not persistent across backend restarts.
- Temporary tokens were not signed JWTs.
- Registration salts could differ from those used by the client to derive its authentication proof.

### Commit

[833357b0 — Authentication files updated](https://github.com/vikramaditya19/Vaultline-Secure-file-vault/commit/833357b09a5fffadce68ecbe8b11b767dc6b4e08)

---

## 2. Password Visibility and Input Styling

### Problem

Debugging login and registration was difficult because entered credentials could not be easily inspected.

### Solution

Followed up on the password visibility functionality introduced during Weeks 1–2.

Updated the input component styling to support:

- Show/hide password functionality.
- Proper positioning of the visibility button.
- Full-width input fields.
- Hover and focus states.
- Improved alignment and usability.

### Files Modified

- `src/components/common/Input.css`

### Commit

[65da89a2 — CSS file updated](https://github.com/vikramaditya19/Vaultline-Secure-file-vault/commit/65da89a296111ae0843a2faa403d01b22550944d)

---

## 3. Frontend and Backend Integration Debugging

### Problem

Although the frontend was configured to use a mock authentication service, login requests were still reaching the actual backend.

This caused inconsistent authentication behavior and made troubleshooting difficult.

### Possible Causes

- Browser caching.
- Vite Hot Module Replacement issues.
- Incorrect service imports.
- Cached frontend modules.
- Frontend and backend endpoint mismatches.

### Debugging Approach

- Inspected browser Network and Console panels.
- Identified the API endpoints receiving authentication requests.
- Reviewed authentication service imports.
- Documented the observed login failures.
- Recorded the development environment and affected files.
- Identified further troubleshooting steps.

### Outcome

Created a detailed debugging log to document the unresolved authentication issue and support subsequent team integration.

### Commit

[9c11671c — Debug and journal added](https://github.com/vikramaditya19/Vaultline-Secure-file-vault/commit/9c11671c82a8e2132de290cd660a181f809f3fbd)

---

## 4. Project Documentation

Organized the engineering journal within the repository using the individual registration number.

### Journal Structure

    journals/
    └── 1024030318-sukhanshmittal/
        ├── week1-2.md
        └── week3-4.md

Documented:

- Backend architecture.
- Authentication troubleshooting.
- Database setup procedures.
- Dependency compatibility issues.
- Development decisions.
- Integration limitations.

### Commit

[4281371b — Renamed journal to week1-2.md](https://github.com/vikramaditya19/Vaultline-Secure-file-vault/commit/4281371b086158635c737342a26e3908de021db0)

---

## 5. Security Automation Using GitHub Actions

**Date:** November 29, 2026

### Objective

Explore automated static security analysis to identify potential security and code quality issues within the repository.

### Implementation

Created a GitHub Actions workflow integrating Codacy Analysis CLI.

The workflow was configured to execute automatically on:

- Pushes to the main branch.
- Pull requests targeting the main branch.
- Scheduled weekly scans.

### Workflow Architecture

    Developer Push / Pull Request
                 |
                 v
          GitHub Actions
                 |
                 v
          Checkout Repository
                 |
                 v
         Codacy Analysis CLI
                 |
                 v
          Generate SARIF Report
                 |
                 v
        GitHub Code Scanning

### Security Considerations

- Referenced the Codacy project token using GitHub Secrets.
- Avoided embedding credentials directly in the workflow.
- Configured permissions for repository access and security report publication.

### File Created

`.github/workflows/codacy.yml`

### Commit

[0f6b9fb1 — Added Codacy security scan workflow](https://github.com/vikramaditya19/Vaultline-Secure-file-vault/commit/0f6b9fb1b38ce9a4770ba4b0c055cb87a65da27d)

---

## 6. Security Scan Results and Troubleshooting

The security workflow was executed using GitHub Actions.

| Stage | Result |
|---|---|
| Workflow initialization | Passed |
| Repository checkout | Passed |
| Codacy Analysis CLI | Passed |
| SARIF report upload | Failed |
| Overall workflow | Failed |

### Outcome

Although the static analysis step completed successfully, uploading the SARIF results to GitHub Code Scanning failed.

The experimental workflow was subsequently removed and is not currently an active security gate.

The complete security scanning and reporting pipeline remains unverified.

### Lessons Learned

- Successful static analysis does not guarantee successful report publication.
- GitHub Actions permissions must be configured correctly.
- CI workflows should be verified from execution to final result.
- Experimental workflows should not be treated as completed security guarantees.

### Evidence

- [GitHub Actions workflow run](https://github.com/vikramaditya19/Vaultline-Secure-file-vault/actions/runs/46288673173)
- [86cbf9a1 — Removed experimental Codacy workflow](https://github.com/vikramaditya19/Vaultline-Secure-file-vault/commit/86cbf9a1b88c8fabad355164918ff0c0a0f7a478)

---

## 7. Final Team Integration

The backend foundation developed during the earlier stages supported subsequent team integration.

The final team implementation introduced:

- Persistent SQLAlchemy authentication.
- Argon2 authentication proof verification.
- Signed JWT access tokens.
- Consistent client salt handling.
- Authenticated encrypted file uploads.
- Encrypted file downloads.
- File sharing and revocation.
- Access control and authorization tests.

The temporary authentication implementation was replaced by the team's persistent authentication solution.

These features represent the final collaborative project outcome rather than solely my individual contributions.

---

## Commit History

| Date | Commit | Contribution |
|---|---|---|
| September 13, 2026 | `65da89a2` | Password visibility CSS improvements |
| September 13, 2026 | `833357b0` | Authentication router refactoring |
| September 13, 2026 | `9c11671c` | Authentication debugging and documentation |
| September 13, 2026 | `4281371b` | Journal organization |
| November 29, 2026 | `0f6b9fb1` | Codacy security scanning workflow |
| November 29, 2026 | `86cbf9a1` | Removal of experimental workflow |

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API development |
| SQLAlchemy | Database ORM |
| PostgreSQL | Relational database |
| Alembic | Database migrations |
| Argon2 | Authentication proof hashing |
| JWT | Token-based authentication |
| React | Frontend |
| Vite | Frontend development server |
| GitHub Actions | CI automation |
| Codacy | Static code analysis |
| SARIF | Security analysis reporting |

---

## Key Learnings

1. API contracts must remain consistent between frontend and backend services.

2. Authentication salt consistency is essential for deterministic key derivation.

3. Mock authentication is useful for debugging but unsuitable for production.

4. Browser developer tools help identify incorrect API requests and integration problems.

5. Security scanning should be automated and verified end to end.

6. Application secrets should be managed through environment variables or GitHub Secrets.

7. Technical documentation makes debugging and collaboration more effective.

---

## Future Improvements

- [ ] Reintroduce a verified automated security scanning workflow.
- [ ] Resolve SARIF report publication issues.
- [ ] Re-run backend integration and authorization tests.
- [ ] Review production security configurations.
- [ ] Explore automated deployment pipelines.
- [ ] Improve backend monitoring and logging.

---

## Conclusion

During these development stages, I contributed to authentication troubleshooting, backend and frontend integration, interface improvements, technical documentation and security automation.

The work strengthened my understanding of REST APIs, authentication systems, database integration, CI/CD pipelines and secure software development practices.

---

**Last Updated:** November 29, 2026  
**Status:** Development contributions documented; security reporting remains open.
