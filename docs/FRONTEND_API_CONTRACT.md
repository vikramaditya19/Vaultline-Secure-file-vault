# Vaultline Frontend API Contract & Client-Server Data Protocol

**Author:** Vikramaditya (`1024030315`)  
**Scope:** Client Network Transport, Serialization Schemas, Error Handling, and Mock Delegation  
**Target:** React 18 Web Crypto Frontend (`localhost:5173`) <-> FastAPI Backend (`localhost:8000`)

---

## 1. Protocol Architecture & Invariants

```text
┌─────────────────────────────────────────────────────────────┐
│                      CLIENT RUNTIME                         │
│                                                             │
│   [ Plaintext Input ] ──► [ Web Crypto AES-256-GCM / RSA ]  │
│                                      │                      │
│                                      ▼                      │
│                         [ Encrypted Envelope ]              │
│                         - Ciphertext (Opaque Blob)          │
│                         - Wrapped DEK (Base64)              │
│                         - Encrypted Metadata (Base64)       │
└──────────────────────────────────────┬──────────────────────┘
                                       │ HTTPS / TLS 1.3
                                       ▼
┌─────────────────────────────────────────────────────────────┐
│                     BACKEND STORAGE LAYER                   │
│                                                             │
│   FastAPI Endpoints (Never inspects or decrypts payloads)   │
│   - /api/auth/*                                             │
│   - /api/files/*                                            │
│   - /api/sharing/*                                          │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Authentication Gateway Endpoints

### 2.1 Fetch Salt
- **Endpoint:** `GET /api/auth/fetch-salt`
- **Query Parameter:** `?email=user%40vaultline.dev`
- **Response Format (JSON):**
  ```json
  {
    "salt": "base64-encoded-16-bytes",
    "hasAccount": true
  }
  ```
- **Client Processing:**
  - Client reads Base64 salt.
  - Passes salt and user password to `deriveAuthAndWrapKeys(password, salt)`.
  - Computes `authProof` and `wrapKey`.

### 2.2 Account Registration
- **Endpoint:** `POST /api/auth/register`
- **Request Body (JSON):**
  ```json
  {
    "email": "user@vaultline.dev",
    "authProof": "base64-encoded-32-byte-hkdf-output",
    "salt": "base64-encoded-16-byte-salt",
    "publicKey": "base64-spki-rsa-public-key",
    "wrappedPrivateKey": "base64-aes-gcm-wrapped-pkcs8-private-key"
  }
  ```
- **Response Body (JSON):**
  ```json
  {
    "userId": "uuid-string-42",
    "email": "user@vaultline.dev",
    "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "tokenType": "bearer"
  }
  ```

### 2.3 User Login
- **Endpoint:** `POST /api/auth/login`
- **Request Body (JSON):**
  ```json
  {
    "email": "user@vaultline.dev",
    "authProof": "base64-encoded-32-byte-hkdf-output"
  }
  ```
- **Response Body (JSON):**
  ```json
  {
    "userId": "uuid-string-42",
    "email": "user@vaultline.dev",
    "publicKey": "base64-spki-rsa-public-key",
    "wrappedPrivateKey": "base64-aes-gcm-wrapped-pkcs8-private-key",
    "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "tokenType": "bearer"
  }
  ```

---

## 3. Encrypted File Storage Endpoints

### 3.1 Upload Encrypted File
- **Endpoint:** `POST /api/files/upload`
- **Headers:** `Authorization: Bearer <token>`
- **Content-Type:** `multipart/form-data; boundary=...`
- **Form Fields:**
  - `file`: Binary file blob containing packed `IV (12 bytes) + Ciphertext + Tag (16 bytes)`.
  - `wrappedDek`: Base64 string of DEK wrapped with owner's public key.
  - `encryptedMetadata`: Base64 string of encrypted JSON metadata blob (`filename`, `mimeType`, `sizeBytes`).
  - `sizeBytes`: Plaintext file size integer for storage quota accounting.
- **Response Body (JSON):**
  ```json
  {
    "fileId": "file-uuid-101",
    "uploadedAt": "2026-09-14T10:00:00.000Z",
    "sizeBytes": 1048576,
    "status": "stored"
  }
  ```

### 3.2 List Vault Files
- **Endpoint:** `GET /api/files`
- **Headers:** `Authorization: Bearer <token>`
- **Response Body (JSON):**
  ```json
  {
    "files": [
      {
        "id": "file-uuid-101",
        "encryptedMetadata": "base64-encrypted-metadata",
        "sizeBytes": 1048576,
        "uploadedAt": "2026-09-14T10:00:00.000Z",
        "isOwner": true,
        "sharedWithCount": 2
      }
    ]
  }
  ```

### 3.3 Download Encrypted File
- **Endpoint:** `GET /api/files/:id/download`
- **Headers:** `Authorization: Bearer <token>`
- **Response Format:**
  - `Content-Type: application/octet-stream`
  - Body: Raw binary bytes containing `IV + Ciphertext + Tag`.
  - Custom Headers:
    - `X-Wrapped-DEK: <base64-wrapped-key>`
    - `X-Encrypted-Metadata: <base64-encrypted-metadata>`

---

## 4. Multi-Party Sharing Endpoints

### 4.1 Share File with Recipient
- **Endpoint:** `POST /api/sharing/share`
- **Headers:** `Authorization: Bearer <token>`
- **Request Body (JSON):**
  ```json
  {
    "fileId": "file-uuid-101",
    "recipientEmail": "colleague@vaultline.dev",
    "recipientWrappedDek": "base64-dek-wrapped-with-recipient-public-key"
  }
  ```
- **Response Body (JSON):**
  ```json
  {
    "shareId": "share-uuid-505",
    "fileId": "file-uuid-101",
    "sharedAt": "2026-09-14T10:15:00.000Z",
    "status": "active"
  }
  ```

---

## 5. Error Code & Fault Mapping

| HTTP Status | Error Identifier | Client Remediation Action |
|---|---|---|
| `401 Unauthorized` | `INVALID_AUTH_PROOF` | Prompt user to verify master password. |
| `401 Unauthorized` | `TOKEN_EXPIRED` | Clear token state and transition to `/login`. |
| `404 Not Found` | `USER_NOT_FOUND` | Salt fetch failed; redirect user to `/register`. |
| `409 Conflict` | `USER_ALREADY_EXISTS` | Registration conflict; display email taken banner. |
| `422 Unprocessable` | `INVALID_MULTIPART_BOUNDARY` | Remove manual `Content-Type` header from Axios instance. |
