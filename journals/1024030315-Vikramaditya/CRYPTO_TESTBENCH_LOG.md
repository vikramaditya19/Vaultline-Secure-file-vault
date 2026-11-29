# Vaultline Client Cryptographic Testbench & Verification Log

**Lead Tester & Author:** Vikramaditya (`1024030315`)  
**Scope:** Client Cryptography, Envelope Key Lifecycles, Service Decoupling, Utility Modules  
**Environment:** Vitest 5.x / Vite 5.4 / Node.js ES2020+ (Web Crypto API Native)

---

## 1. Test Suite Summary Matrix

| Module | Test File | Test Cases | Execution Status | Standards Verified |
|---|---|---|---|---|
| **Key Derivation & Split** | `src/crypto/crypto.test.js` | 2 | ✅ PASS | PBKDF2 (600k iter), HKDF-SHA256 |
| **Envelope Encryption & Sharing** | `src/crypto/crypto.test.js` | 4 | ✅ PASS | AES-256-GCM, RSA-OAEP 2048, Tag Auth |
| **Service Layer Delegation** | `src/services/fileService.test.js` | 3 | ✅ PASS | Mock/Live API Decoupling |
| **Formatting Helpers** | `src/utils/formatters.test.js` | 10 | ✅ PASS | IEEE 1541 Bytes, ISO 8601 Dates |
| **Input Validation Engine** | `src/utils/validators.test.js` | 9 | ✅ PASS | Password Complexity & Email RFC 5322 |

---

## 2. Detailed Test Vector Validations

### 2.1 Cryptographic Key Derivation Determinism
- **Objective:** Verify that given identical password and 16-byte salt, `deriveAuthAndWrapKeys` produces identical Base64 `authProof` while maintaining an isolated, non-exportable `wrapKey`.
- **Result:** PASSED. Deterministic output achieved across repeat runs. Zero discrepancy between client proof generations.

### 2.2 Envelope Encryption & Zero-Re-encryption Sharing
- **Objective:** Validate that a file encrypted with an ephemeral AES-256-GCM DEK can be shared with a recipient user purely by re-wrapping the DEK with the recipient's RSA-OAEP public key.
- **Workflow Verified:**
  1. Alice encrypts payload `finances.txt` with random DEK.
  2. Alice wraps DEK with Alice's public key (`aliceWrappedDek`).
  3. Alice unwraps DEK with Alice's private key and re-wraps it with Bob's public key (`bobWrappedDek`).
  4. Bob unwraps `bobWrappedDek` with Bob's private key.
  5. Bob decrypts `finances.txt` and recovers the exact original plaintext.
- **Result:** PASSED. Verified zero bytes of file ciphertext were re-encrypted.

### 2.3 AEAD Tamper Resistance (Bit-Flip Rejection)
- **Objective:** Ensure that any modification to the ciphertext or authentication tag immediately causes decryption failure.
- **Result:** PASSED. Inverting a single bit in the ciphertext triggered an authentication tag verification failure inside `crypto.subtle.decrypt()`, preventing corrupt or tampered data execution.

---

## 3. Automated Verification Checklist

- [x] All cryptographic primitives run native in browser Web Crypto API without polyfills.
- [x] No plaintext passwords, keys, or file bytes are ever logged or persisted.
- [x] Clean Vitest test runs with zero warnings or unhandled promise rejections.
- [x] Production build bundle verified with 0 module warnings (`npm run build`).
