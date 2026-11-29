# Architecture

## Components

```mermaid
flowchart LR
    subgraph Browser["Browser (trusted)"]
        UI["Pages and components"] --> State["Contexts and hooks"]
        State --> Crypto["src/crypto<br/>Web Crypto API"]
        State --> Services["src/services<br/>Axios"]
    end
    subgraph Server["Server (stores ciphertext)"]
        API["FastAPI routers"] --> Access["Access checks"]
        API --> ORM["SQLAlchemy"]
        ORM --> DB[("SQLite or PostgreSQL")]
        API --> Disk[("uploads/*.enc")]
    end
    Services -- "/api over HTTP(S)" --> API
```

| Layer | Location | Rule |
|---|---|---|
| Interface | `src/pages`, `src/components` | No direct key handling beyond calling `src/crypto` |
| Session | `src/context`, `src/hooks` | Keys live here, in memory only |
| Cryptography | `src/crypto` | All plaintext handling happens here |
| Services | `src/services`, `src/api` | HTTP only, plus recipient key pins |
| Routes | `backend-integration/app/routers` | Authenticate, authorize, validate |
| Access rules | `app/routers/access.py` | Every file route checks ownership or a share here |
| Storage | `app/models.py`, `app/storage.py` | Rows in the database, ciphertext on disk |

## Keys

```mermaid
flowchart TD
    P["Password + 16-byte salt"] --> K["PBKDF2-SHA-256, 600,000 iterations"]
    K --> A["HKDF 'vaultline-auth-v1'<br/>auth proof"]
    K --> W["HKDF 'vaultline-wrap-v1'<br/>wrap key"]
    A --> S["Sent to server, stored as Argon2id hash"]
    W --> PK["Encrypts the RSA-3072 private key"]
    F["Random AES-256 key per file"] --> C["Encrypts content and metadata"]
    F --> E["Wrapped with each reader's RSA public key"]
```

After sign-in the private key is held as a non-extractable `CryptoKey`. The public key is derived from it in the browser, so the owner's envelope never depends on what the server says their public key is.

## Registration and sign-in

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as Server
    Note over B: Register
    B->>B: Make salt, derive proof and wrap key, make RSA pair
    B->>S: email, proof, salt, public key, encrypted private key
    S->>S: Argon2id(proof), keep the salt exactly as sent
    S-->>B: token
    Note over B: Sign in later
    B->>S: email
    S-->>B: salt
    B->>B: Derive the same proof and wrap key
    B->>S: email, proof
    S-->>B: token, encrypted private key
    B->>B: Decrypt private key
```

## Upload and share

```mermaid
sequenceDiagram
    participant O as Owner
    participant S as Server
    participant R as Recipient
    O->>O: New file key, encrypt content and metadata
    O->>S: ciphertext, encrypted metadata, wrapped key
    O->>S: Look up recipient public key
    S-->>O: public key
    O->>O: Show fingerprint, compare with pin
    O->>O: Unwrap file key, wrap it for the recipient
    O->>S: recipient envelope
    R->>S: Download
    S-->>R: ciphertext and the recipient's envelope
    R->>R: Unwrap and decrypt
```

## Revoke and re-encrypt

Plain revocation deletes the share row. Revocation with re-encryption happens in the owner's browser and replaces the file in one request.

```mermaid
sequenceDiagram
    participant O as Owner
    participant S as Server
    O->>S: Look up keys of the people who keep access
    O->>O: Stop if any pinned fingerprint changed
    O->>S: Download current ciphertext
    O->>O: Decrypt, make new key, encrypt, wrap for each reader
    O->>S: POST /files/{id}/rotate
    S->>S: Check the list covers exactly the remaining readers
    S->>S: Swap ciphertext and envelopes, delete revoked share
    S->>S: Remove the old ciphertext
```

If the share list changed in the meantime the server answers 409 and nothing is replaced.

## Password change

The browser decrypts the private key with the old password, encrypts it again under a wrap key from the new password and a new salt, and sends both proofs. The RSA pair is unchanged, so no file or share is touched. Each token carries a fingerprint of the stored credential, so tokens issued before the change stop working.

## Data model

```mermaid
erDiagram
    users ||--o{ files : owns
    users ||--o{ shares : receives
    files ||--o{ shares : "shared through"
    users ||--o{ activity_events : sees
    users {
        string id PK
        string email UK
        string hashed_auth_proof
        string salt
        text public_key
        text wrapped_private_key
    }
    files {
        string id PK
        string owner_id FK
        string ciphertext_path
        text encrypted_metadata
        text wrapped_key
        bigint size_bytes
    }
    shares {
        string file_id PK, FK
        string recipient_id PK, FK
        text wrapped_key_for_recipient
        datetime shared_at
    }
    activity_events {
        int id PK
        string user_id FK
        string actor_email
        string action
        string file_id
        string target_email
        datetime created_at
    }
```

`activity_events.file_id` is deliberately not a foreign key, so history survives file deletion.

## Design decisions

| Decision | Reason | Cost |
|---|---|---|
| One key per file, wrapped per reader | Sharing adds a small envelope instead of copying the file | Re-keying means re-encrypting and re-uploading |
| Separate auth proof and wrap key | What the server receives cannot decrypt anything | Two derivations to keep consistent |
| Keys only in memory | Nothing decrypting is left on disk | A page refresh signs you out |
| SQLite by default | No setup for a demo | One server only |
| Rate limiting in process memory | No extra service | Resets on restart, not shared between workers |
