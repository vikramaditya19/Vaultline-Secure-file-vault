# API reference

Base path `/api`. Bodies are JSON unless marked multipart. "Token" routes need `Authorization: Bearer <token>`. Interactive docs are at `/docs` on the backend.

## Authentication

| Method and path | Auth | Body | Returns |
|---|---|---|---|
| `POST /auth/register` | none | `email`, `authProofB64`, `saltB64`, `publicKeyB64`, `wrappedPrivateKeyB64` | 201, session |
| `POST /auth/fetch-salt` | none | `email` | `salt` |
| `POST /auth/login` | none | `email`, `authProofB64` | session |
| `POST /auth/change-password` | token | `currentAuthProofB64`, `newAuthProofB64`, `newSaltB64`, `newWrappedPrivateKeyB64` | session with a new token |
| `POST /auth/logout` | token | | `success` |
| `GET /auth/me` | token | | `id`, `email` |
| `POST /auth/lookup-public-key` | token | `email` | `userId`, `email`, `publicKeyB64` |

A session is `{ user: { id, email }, token, wrappedPrivateKeyB64, salt }`.

`register`, `fetch-salt`, `login` and `change-password` allow 10 attempts a minute per address and email, and 60 a minute per address. Beyond that they return 429 with `Retry-After`.

## Files

| Method and path | Who | Body | Returns |
|---|---|---|---|
| `POST /files/upload` | token | multipart: `ciphertext`, `encryptedMetadata`, `wrappedKey`, `sizeBytes` | 201, `id`, `sizeBytes`, `createdAt` |
| `GET /files` | token | | `files`: owned and shared, newest first |
| `GET /files/{id}` | owner or recipient | | file item plus `sharedWithCount` |
| `GET /files/{id}/download` | owner or recipient | | ciphertext bytes |
| `POST /files/{id}/rotate` | owner | multipart: `ciphertext`, `encryptedMetadata`, `wrappedKey`, `recipients`, optional `revokeEmail` | file detail |
| `DELETE /files/{id}` | owner | | `success`, `message` |

A file item is `{ id, ownerId, isOwner, encryptedMetadataB64, wrappedKeyB64, sizeBytes, createdAt }`. `wrappedKeyB64` is always the envelope for the caller.

Download puts the envelope in headers: `X-Encrypted-Metadata`, `X-Wrapped-Key`, `X-File-Id`.

`recipients` is a JSON string, `[{"email": "...", "wrappedKey": "..."}]`. It must list everyone who keeps access, once each. If `revokeEmail` is given, that person is left out and removed.

## Sharing

| Method and path | Who | Body | Returns |
|---|---|---|---|
| `POST /sharing/share` | owner | `fileId`, `recipientEmail`, `wrappedKeyForRecipient` | 201 |
| `GET /sharing/file/{id}` | owner | | `fileId`, `shares` |
| `DELETE /sharing/revoke` | owner | `fileId`, `recipientEmail` | `success`, `message` |
| `GET /sharing/shared-with-me` | token | | `files` with `ownerEmail` |

## Activity

| Method and path | Auth | Query | Returns |
|---|---|---|---|
| `GET /activity` | token | `limit` 1 to 200, default 50 | `events`, newest first |

An event is `{ id, action, actorEmail, targetEmail, fileId, createdAt }`.

Actions: `account.created`, `account.signed_in`, `account.sign_in_failed`, `account.password_changed`, `file.uploaded`, `file.downloaded`, `file.deleted`, `file.shared`, `file.revoked`, `file.key_rotated`.

## Service

| Path | Returns |
|---|---|
| `GET /` | name, version, status |
| `GET /health` | API and database status |

(These two are not under `/api`.)

## Errors

| Status | Meaning |
|---|---|
| 400 | Sharing with or revoking yourself |
| 401 | Missing, expired or retired token, or wrong sign-in details |
| 403 | Not the owner, or wrong current password |
| 404 | No such account, file or share. Reads of a file you cannot access also return 404 |
| 409 | Duplicate account or share, or the share list changed during rotation |
| 413 | Upload over the size limit |
| 422 | Invalid request |
| 429 | Too many attempts |
