# Vaultline Frontend Architecture & Component Specification

**Author:** Vikramaditya (`1024030315`)  
**Scope:** Client-Side Single Page Application (SPA), Component Hierarchy & State Flow  
**Target:** React 18.3+, Vite 5.4+, Modern Browsers (ES2020+)

---

## 1. System Architecture Overview

The Vaultline frontend is engineered as a privacy-preserving Single Page Application. It decouples UI rendering from underlying transport and cryptographic mechanics through a three-layer architectural pattern:

```text
┌─────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                      │
│   Pages (Dashboard, Files, Details) + Reusable Components   │
└──────────────────────────────┬──────────────────────────────┘
                               │ calls
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                   STATE & ORCHESTRATION                     │
│    Custom Hooks (useAuth, useFiles) & React Context State   │
└──────────────┬───────────────────────────────┬──────────────┘
               │                               │
               ▼                               ▼
┌──────────────────────────────┐ ┌────────────────────────────┐
│      CRYPTO PIPELINE         │ │     SERVICE ABSTRACTION    │
│  Web Crypto API (Subtle)     │ │  fileService, authService  │
│  Envelope Encryption, HKDF   │ │  Axios Client / Mock Layer │
└──────────────────────────────┘ └────────────────────────────┘
```

---

## 2. Directory Structure & Responsibilities

```text
src/
├── api/
│   ├── apiClient.js          # Axios instance with auth interceptors
│   └── endpoints.js          # REST API route definitions
├── components/
│   ├── common/               # Modals, buttons, spinners, tooltips
│   ├── files/                # FileList, FileCard, FileUploadModal, ShareModal
│   └── layout/               # AppLayout, AuthLayout, Navbar, Sidebar
├── context/
│   └── AuthContext.jsx       # Auth state & ephemeral private key store
├── crypto/
│   ├── cryptoUtils.js        # Base64, ArrayBuffer & IV generators
│   ├── fileCrypto.js         # AES-256-GCM file encryption & DEK wrapping
│   ├── keyManagement.js      # RSA key pair generation & wrapping
│   └── passwordAuth.js       # PBKDF2 (600k iter) & HKDF subkey split
├── hooks/
│   ├── useAuth.js            # Consumer hook for AuthContext
│   └── useFiles.js           # File management, upload & decrypt hooks
├── pages/
│   ├── DashboardPage.jsx     # Overview metrics & quick upload
│   ├── FileDetailsPage.jsx   # Metadata, access list & decrypt action
│   ├── FilesPage.jsx         # Vault file listing & filter controls
│   ├── LoginPage.jsx         # Salt fetch & client proof submission
│   ├── RegisterPage.jsx      # Keypair generation & registration
│   └── SharedPage.jsx        # Incoming shared files interface
├── services/
│   ├── authService.js        # Facade delegating to mock or apiClient
│   ├── fileService.js        # File upload/download abstraction
│   ├── sharingService.js     # Key re-wrapping and share delegation
│   └── mock/                 # Local in-memory fixture providers
├── styles/
│   ├── components.css        # Reusable component stylesheets
│   ├── global.css            # Base resets and typography
│   └── variables.css         # CSS design tokens & theme variables
└── utils/
    ├── formatters.js         # Byte sizes, relative time, extensions
    └── validators.js         # Email & password validation rules
```

---

## 3. Component Hierarchy

```text
<App>
  └── <AuthProvider>
        └── <BrowserRouter>
              <Routes>
                <!-- Public Routes -->
                <Route element={<AuthLayout />}>
                  <Route path="/login" element={<LoginPage />} />
                  <Route path="/register" element={<RegisterPage />} />
                </Route>
                <Route path="/demo" element={<ProductDemoPage />} />
                <Route path="/" element={<LandingPage />} />

                <!-- Protected Vault Routes -->
                <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
                  <Route path="/dashboard" element={<DashboardPage />} />
                  <Route path="/files" element={<FilesPage />} />
                  <Route path="/files/:id" element={<FileDetailsPage />} />
                  <Route path="/shared" element={<SharedPage />} />
                  <Route path="/settings" element={<SettingsPage />} />
                </Route>
              </Routes>
```

---

## 4. State Flow & Ephemeral Key Protection

1. **Authentication:**
   - User inputs password.
   - `AuthContext` triggers `deriveAuthAndWrapKeys(password, salt)`.
   - `authProof` is transmitted to `/api/auth/login`.
   - `wrapKey` unwraps the user's RSA private key.
   - The unwrapped `CryptoKey` is retained **strictly in memory** in `AuthContext` state.

2. **File Upload:**
   - User selects file.
   - `useFiles` generates fresh AES-256-GCM DEK.
   - `fileCrypto.encryptFile()` encrypts binary content with random 12-byte IV.
   - DEK is wrapped with owner's RSA public key.
   - File metadata is encrypted with metadata IV.
   - Single multipart payload dispatched to `/api/files/upload`.

3. **Logout:**
   - `logout()` sets user state and private key to `null`.
   - Browser garbage collects key references from volatile heap.
