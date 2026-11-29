# Vaultline Frontend Developer & Integration Guide

**Author:** Vikramaditya (`1024030315`)  
**Target Audience:** Frontend Engineers, Full-Stack Contributors, QA Engineers  
**Project:** Vaultline Secure File Vault Frontend (`React 18.3` + `Vite 5.4`)

---

## 1. Quick Start

### 1.1 Prerequisites
- **Node.js:** 18.0.0 or later (ES2020+ native Web Crypto support)
- **Package Manager:** `npm` 9+ or `pnpm` 8+

### 1.2 Installation
```bash
# Clone the repository
git clone https://github.com/vikramaditya19/Vaultline-secure-file-vault.git
cd Vaultline-secure-file-vault

# Install dependencies
npm install
```

### 1.3 Running Development Server
```bash
# Start local Vite development server on http://localhost:5173
npm run dev
```

---

## 2. Environment Configuration

Vaultline supports seamless runtime switching between local in-memory mock fixtures and the live FastAPI backend via environment flags:

Create or edit `.env` in the root directory:

```env
# Set to 'false' to connect to live FastAPI backend at localhost:8000
# Set to 'true' to run entirely self-contained in browser memory
VITE_USE_MOCK=false

# API Gateway base URL
VITE_API_BASE_URL=http://localhost:8000
```

---

## 3. Architectural Best Practices

1. **Keep Cryptography Independent:**
   - Always place cryptographic operations inside `src/crypto/`.
   - Never import React hooks or DOM elements directly inside `fileCrypto.js` or `passwordAuth.js`.
   - Keep crypto functions pure and testable via Vitest.

2. **Strict Service Abstraction:**
   - UI pages should **never** import `axios` directly.
   - All network calls must pass through `src/services/` facades (`fileService`, `authService`, `sharingService`).
   - This ensures the UI remains completely decoupled from endpoint schema changes.

3. **Ephemeral Key Security:**
   - Never store private keys or decrypted DEKs in `localStorage` or `sessionStorage`.
   - Keep key instances strictly inside React closure state in `AuthContext`.
   - Ensure `logout()` clears all key references to allow garbage collection.

---

## 4. Quality & Build Verification

```bash
# Run unit test suites
npm run test

# Run code linter
npm run lint

# Compile production bundle
npm run build

# Preview production build locally
npm run preview
```
