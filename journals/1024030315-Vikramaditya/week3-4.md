# Vaultline Frontend & Integration Testing — Build & Troubleshooting Log (Weeks 3–4)

**Contributor:** Vikramaditya  
**Roll / Registration Number:** `1024030315`  
**Primary Focus:** End-to-End Frontend Integration, Axios Multipart Boundary Resolution, Zero-Leakage Memory Lifecycle

---

## Session Overview

**Goal:** Integrate the React Web Crypto client (`localhost:5173`) with the live FastAPI backend (`localhost:8000`), diagnose and resolve client-side upload payload issues, ensure bulletproof cryptographic key lifecycle management in React memory, and verify end-to-end zero-knowledge file encryption/decryption flows.

**Status:** ✅ RESOLVED — Full client-side cryptographic pipeline verified against live backend contracts. Zero plaintext leakage, seamless file sharing via DEK re-wrapping, and 100% clean production builds.

---

## Issues Faced & Solutions

### 1. Axios Multipart Boundary Stripping on Binary Uploads

**Problem:**
- When uploading encrypted file blobs along with JSON metadata (wrapped DEK, IV, encrypted filename), the backend returned HTTP 422 Unprocessable Entity or HTTP 400 Bad Request stating the multipart body was malformed.

**Root cause:**
- The shared Axios client set `Content-Type: application/json` for every request, so a `FormData` upload was not sent as multipart with its boundary.

> [!TIP]
> **Solution:** Removed the global header and cleared it for the upload (`headers: { 'Content-Type': undefined }`), so the browser adds the multipart header and boundary. See `src/services/fileService.js`.

---

### 2. Maximum Call Stack Size Exceeded on Large File Base64 Conversions

**Problem:**
- Converting file ciphertext `Uint8Array` to Base64 using `String.fromCharCode.apply(null, uint8Array)` worked during small test fixtures (< 64 KB), but threw `RangeError: Maximum call stack size exceeded` when testing files larger than 100 KB.

**Root cause:**
- JavaScript engines impose strict argument count limits (typically 65,536 arguments) when using `.apply()` or spread syntax `...uint8Array`.

> [!TIP]
> **Solution:** Implemented chunked binary conversion processing 32,768 bytes per iteration, or utilizing direct binary `Blob` transfers instead of unnecessary Base64 serialization for raw file payloads.

---

### 3. Key Isolation & React Context Memory Boundaries

**Problem:**
- Ensuring the decrypted RSA private key remains strictly isolated to active browser RAM without being accessible via React DevTools or third-party extension inspection.

**Root cause:**
- Exposing unwrapped CryptoKey instances in global state or unprotected refs increases the threat surface for client-side side-channel inspection.

> [!TIP]
> **Solution:** Confined the unwrapped private key exclusively to `AuthContext` closure state. When the user logs out, the state is set to `null`, so the page drops its references to the key.

---

### 4. Zero-Re-encryption Multi-User Sharing Verification

**Problem:**
- Verifying that sharing a file with another user never requires decrypting the file content on either the client or the server.

**Root cause:**
- Ensuring the frontend strictly follows the envelope encryption protocol:
  1. Fetch recipient's public key from `/api/auth/lookup-public-key`.
  2. Unwrap original file DEK using current user's private key.
  3. Wrap the DEK with recipient's public key using RSA-OAEP.
  4. Submit new wrapped DEK to `/api/sharing/share`.

> [!TIP]
> **Solution:** Sharing wraps the existing file key for the recipient, so the file is never re-encrypted or uploaded again. At mid-semester the browser still downloaded it to read the key; the end-semester release removed that download.
