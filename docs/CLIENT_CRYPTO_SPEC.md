# Vaultline Client Cryptographic Specification

**Author:** Vikramaditya (`1024030315`)  
**Domain:** Client-Side Web Crypto Subsystem & Key Lifecycle  
**Compliance:** NIST SP 800-132, RFC 5869 (HKDF), RFC 3394 (AES-KW), RFC 5116 (AEAD)

---

## 1. Cryptographic Primitive Catalog

| Function | Algorithm | Parameters / Standard | Purpose |
|---|---|---|---|
| **Password Hashing (Client)** | PBKDF2 | HMAC-SHA-256, 600,000 rounds, 32-byte output | Derives Master Derived Key (MDK) |
| **Key Derivation (Split)** | HKDF-Expand | SHA-256, Info strings, 32-byte output | Splits MDK into `authProof` & `wrapKey` |
| **Private Key Wrapping** | AES-KW | 256-bit key, RFC 3394 compliant | Wraps RSA Private Key at rest |
| **Asymmetric Key Exchange** | RSA-OAEP | 2048-bit modulus, $e=65537$, SHA-256 digest | Wraps AES-256 DEK per user |
| **Symmetric File Encryption** | AES-256-GCM | 256-bit key, 12-byte IV, 128-bit auth tag | Encrypts file payload and metadata |
| **Entropy Generation** | CSPRNG | `crypto.getRandomValues()` | Salts, IVs, AES keys |

---

## 2. Derivation & Subkey Protocol

### 2.1 Master Derived Key (MDK) Generation
$$\text{MDK} = \text{PBKDF2-HMAC-SHA256}(\text{Password}, \text{Salt}, 600000, 32)$$
- The `Salt` is 16 cryptographically random bytes generated client-side during registration.
- PBKDF2 execution time is targeted at ~300ms on modern desktop hardware to deter offline dictionary attacks.

### 2.2 HKDF Subkey Bifurcation
$$\text{authProof} = \text{HKDF-Expand}(\text{PRK}=\text{MDK}, \text{info}=\texttt{"vaultline-auth-proof-v1"}, L=32)$$
$$\text{wrapKey} = \text{HKDF-Expand}(\text{PRK}=\text{MDK}, \text{info}=\texttt{"vaultline-private-key-wrap-v1"}, L=32)$$

- `authProof` is converted to Base64 and sent to `/api/auth/login` or `/api/auth/register`.
- `wrapKey` is imported as an AES-KW `CryptoKey` with `extractable = false` for wrapping and unwrapping the RSA private key.

---

## 3. Envelope Encryption Lifecycle

### 3.1 File Encryption
1. Client generates a 256-bit AES-GCM Data Encryption Key (DEK):
   ```javascript
   const dek = await crypto.subtle.generateKey(
     { name: 'AES-GCM', length: 256 },
     true,
     ['encrypt', 'decrypt']
   );
   ```
2. Client generates a random 12-byte IV:
   ```javascript
   const contentIv = crypto.getRandomValues(new Uint8Array(12));
   ```
3. File binary content is encrypted with AES-256-GCM.
4. The DEK is exported to raw format and wrapped using the owner's RSA-OAEP public key:
   ```javascript
   const wrappedKey = await crypto.subtle.wrapKey(
     'raw',
     dek,
     ownerPublicKey,
     { name: 'RSA-OAEP', hash: 'SHA-256' }
   );
   ```

### 3.2 File Sharing
To share a file with Recipient $R$:
1. Current user retrieves original wrapped DEK and unwraps it using their local private key:
   ```javascript
   const dek = await crypto.subtle.unwrapKey(
     'raw',
     wrappedKeyBytes,
     userPrivateKey,
     { name: 'RSA-OAEP', hash: 'SHA-256' },
     { name: 'AES-GCM' },
     true,
     ['encrypt', 'decrypt']
   );
   ```
2. The unwrapped DEK is wrapped with Recipient $R$'s public key:
   ```javascript
   const recipientWrappedKey = await crypto.subtle.wrapKey(
     'raw',
     dek,
     recipientPublicKey,
     { name: 'RSA-OAEP', hash: 'SHA-256' }
   );
   ```
3. Only `recipientWrappedKey` is submitted to the backend. The file ciphertext is **never modified or re-encrypted**.
