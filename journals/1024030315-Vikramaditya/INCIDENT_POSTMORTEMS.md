# Vaultline Client Incident Post-Mortems & Engineering Retrospective

**Lead Investigator & Author:** Vikramaditya (`1024030315`)  
**Domain:** Client Engineering, Web Crypto Integration, Memory & Network Troubleshooting  
**Scope:** Chronological Post-Mortems of Technical Incidents (Weeks 1–4)

---

## Post-Mortem 01: The Password-Derived File Key Architectural Flaw

### Summary
During the initial design phase of the Vaultline frontend, the encryption key for file payloads was derived directly from the user's master password (`PBKDF2(password) -> AES-256 Key`). When attempting to specify the multi-user file sharing feature, it became immediately apparent that this model rendered sharing impossible without revealing the user's master password to the recipient or re-encrypting the entire file.

### Impact
- Inability to support multi-tenant vault sharing.
- Critical architectural blocker for project milestone 1.

### Root Cause
Conflation of **Authentication** (proving user identity to an access gate) and **Authorization/Encryption** (granting specific decryption capability for an isolated data object). A password-derived symmetric key creates a single monolithic trust domain.

### Remediation & Architectural Resolution
Adopted an **Envelope Encryption Model**:
1. Every file receives an ephemeral, cryptographically random AES-256-GCM Data Encryption Key (DEK).
2. The DEK is encrypted (wrapped) with the file owner's RSA-OAEP 3072-bit public key.
3. Sharing a file with User $B$ involves unwrapping the DEK locally with User $A$'s private key and re-wrapping the same DEK with User $B$'s public key.
4. The file ciphertext is uploaded once and never re-encrypted during sharing operations.

### Prevention & Lessons Learned
- In zero-knowledge multi-party applications, file data keys must always be decoupled from user identity keys.
- Envelope encryption is the gold standard for access delegation without re-encryption overhead.

---

## Post-Mortem 02: Privilege Leakage via Monolithic Server Authentication

### Summary
When transmitting credentials for account login, an early draft contemplated sending the derived key directly to the server. If the server possessed the same derived key used to unwrap the local RSA private key, a rogue server administrator or database breach would allow unauthorized decryption of all user data.

### Impact
- Compromised zero-knowledge guarantee.
- Exposure of user data keys to backend infrastructure.

### Root Cause
Failure of privilege separation: allowing a single master secret to perform dual roles (authenticating to the server while simultaneously serving as a key-wrapping key).

### Remediation & Architectural Resolution
Introduced **HKDF Subkey Separation**:
1. Derive a 256-bit Master Derived Key (MDK) via PBKDF2 (600,000 iterations).
2. Apply RFC 5869 HKDF-Expand with distinct context strings:
   - `authProof = HKDF-Expand(MDK, "vaultline-auth-proof-v1", 32)`
   - `wrapKey = HKDF-Expand(MDK, "vaultline-private-key-wrap-v1", 32)`
3. `authProof` is transmitted over TLS to the backend, where it is hashed with Argon2id.
4. `wrapKey` is imported as a non-extractable CryptoKey and strictly retained in client memory.
5. Even if an attacker gains full access to the backend database, they obtain only the salted Argon2id hash of `authProof`, from which `wrapKey` cannot be derived.

---

## Post-Mortem 03: Multipart Header Stripping on Axios Ciphertext Uploads

### Summary
When submitting encrypted binary blobs along with metadata fields via `fileService.uploadFile()`, backend FastAPI endpoints responded with `HTTP 422 Unprocessable Entity` or `HTTP 400 Bad Request` stating the multipart boundary was missing.

### Impact
- File upload pipeline completely broken during initial integration testing.

### Root Cause
An explicit request header was configured:
```javascript
headers: { 'Content-Type': 'multipart/form-data' }
```
When Axios or standard fetch is instructed to set `'Content-Type': 'multipart/form-data'` explicitly, it overrides the browser's native multipart form handler. The browser-generated boundary delimiter (e.g. `boundary=----WebKitFormBoundaryX7Y8Z9`) is omitted, resulting in an unparseable payload at the server.

### Remediation
Removed manual `Content-Type` header declarations for FormData submissions, allowing the browser's HTTP client to inject the required boundary automatically:
```javascript
// Correct implementation in fileService.js:
const formData = new FormData();
formData.append('file', ciphertextBlob);
formData.append('encryptedMetadata', encryptedMetadataB64);
// Do NOT set Content-Type header manually
await apiClient.post(ENDPOINTS.FILES.UPLOAD, formData);
```

---

## Post-Mortem 04: V8 Maximum Call Stack Limit on Binary ArrayBuffer Conversions

### Summary
When testing file uploads with larger documents (>150 KB), the browser console threw an uncaught exception: `RangeError: Maximum call stack size exceeded`.

### Impact
- Encryption crashed for any file larger than trivial text snippets.

### Root Cause
The binary-to-Base64 utility originally used:
```javascript
const binaryString = String.fromCharCode.apply(null, uint8Array);
```
The JavaScript V8 engine enforces a maximum call stack argument limit (typically 65,536 items). Spreading or applying a large `Uint8Array` as function arguments overflows the execution stack.

### Remediation
Refactored binary conversion into chunked processing blocks (8,192 bytes per chunk), or directly transmitting binary `Blob` objects via FormData:
```javascript
export function bufferToBase64(buffer) {
  const bytes = new Uint8Array(buffer);
  const CHUNK_SIZE = 8192;
  let binary = '';
  for (let i = 0; i < bytes.length; i += CHUNK_SIZE) {
    const chunk = bytes.subarray(i, Math.min(i + CHUNK_SIZE, bytes.length));
    binary += String.fromCharCode.apply(null, chunk);
  }
  return btoa(binary);
}
```

---

## Post-Mortem 05: Session State Retention vs Zero-Knowledge Storage Tradeoff

### Summary
During UX evaluation, team members observed that refreshing the browser tab immediately logged the user out and required re-entering the master password.

### Impact
- Evaluator friction during page refresh testing.

### Root Cause
Intentional security design: unwrapped private keys were not persisted to `localStorage` or `sessionStorage`.

### Retrospective Decision
The team confirmed this is an essential security invariant, not a defect:
1. `localStorage` persists data in plaintext on the user's hard drive and is accessible to any script executing in the origin context (susceptible to XSS).
2. Storing an unwrapped RSA private key on disk completely defeats zero-knowledge envelope encryption.
3. Vaultline maintains the private key exclusively in React closure state memory (`AuthContext`). Upon page refresh or browser termination, the key is purged from volatile memory.
