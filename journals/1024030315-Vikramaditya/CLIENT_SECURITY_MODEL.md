# Vaultline Client-Side Zero-Knowledge Security Model

**Author:** Vikramaditya (`1024030315`)  
**Component:** Client Security Perimeter & Web Crypto Subsystem  
**Specification Version:** 1.0.0

---

## 1. Executive Summary

Vaultline enforces a strict **Zero-Knowledge Architecture (ZKA)** at the browser boundary. All cryptographic operations—including key generation, key wrapping, symmetric file encryption, and metadata obfuscation—execute client-side inside the Web Crypto API (`window.crypto.subtle`).

The untrusted backend infrastructure (FastAPI, PostgreSQL, file system storage) functions purely as a blind storage and relay mechanism. At no point in time does plaintext data, file encryption keys (DEKs), or unwrapped user private keys traverse the network or persist on the server.

---

## 2. Security Boundaries & Trust Zones

```text
┌────────────────────────────────────────────────────────┐
│               TRUSTED ZONE (Browser Client)            │
│                                                        │
│  - User Password in RAM during key derivation          │
│  - Unwrapped RSA Private Key (Memory-only, non-export) │
│  - Ephemeral AES-256-GCM Data Encryption Keys (DEKs)   │
│  - Plaintext Files & Original Metadata                 │
└──────────────────────────┬─────────────────────────────┘
                           │ TLS 1.3 / HTTPS
                           ▼
┌────────────────────────────────────────────────────────┐
│            UNTRUSTED ZONE (Backend & Network)          │
│                                                        │
│  - authProof (Base64 string, salted & hashed)          │
│  - Wrapped RSA Private Key (AES-KW ciphertext)         │
│  - RSA Public Key (SPKI format)                        │
│  - Wrapped DEKs (RSA-OAEP ciphertext)                  │
│  - Encrypted File Blobs & Encrypted Metadata           │
└────────────────────────────────────────────────────────┘
```

---

## 3. Core Cryptographic Invariants

| Invariant | Guarantee | Technical Implementation |
|---|---|---|
| **Zero Server Knowledge** | Server cannot decrypt user files under any condition. | Files encrypted with local AES-256-GCM DEK prior to transmission. |
| **Privilege Separation** | Server auth proof cannot be used to unwrap private keys. | PBKDF2 master key split via HKDF into distinct `authProof` and `wrapKey`. |
| **No Key Reuse** | Compromise of one file key never affects other files. | Fresh random 256-bit DEK generated for every single file. |
| **Replay & Tamper Resistance** | File ciphertext cannot be silently modified. | AES-256-GCM generates a 128-bit authentication tag verified on decryption. |
| **Ephemeral Memory Retention** | Unwrapped private keys never touch persistent client storage. | Kept exclusively in React state closure; purged immediately on logout. |

---

## 4. Threat Matrix & Defensive Countermeasures

### 4.1 Compromised Database or Server Administrator
- **Threat:** Malicious actor acquires full SQL database dump and storage volume.
- **Defense:**
  - Files are stored as opaque binary ciphertext.
  - DEKs are encrypted with RSA-OAEP 2048-bit public keys.
  - Private keys are stored encrypted under AES-KW `wrapKey`.
  - The `wrapKey` is derived from user password via 600,000 PBKDF2 rounds and **never transmitted**.
  - Attacker cannot decrypt file content or reconstruct keys without the plaintext user password.

### 4.2 Man-in-the-Middle (MitM) Attack
- **Threat:** Network eavesdropper intercepts transit payloads.
- **Defense:**
  - Double encryption: Standard TLS 1.3 transport security layered on top of end-to-end Web Crypto application-layer encryption.
  - Even if TLS terminates at an inspecting proxy, all application data remains encrypted ciphertext.

### 4.3 Malicious File Sharing / Key Poisoning
- **Threat:** A compromised sender attempts to inject malicious DEK or corrupted payload.
- **Defense:**
  - Recipient validates AES-GCM 128-bit authentication tag upon decryption.
  - Any bit-flip in ciphertext or metadata causes Web Crypto `decrypt()` to throw an authentication tag mismatch error, halting file recovery.
