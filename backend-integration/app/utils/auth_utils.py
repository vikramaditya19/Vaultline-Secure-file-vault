"""Argon2id hashing of the browser-derived auth proof.

The browser runs PBKDF2 and HKDF over the password and sends only the auth
proof. Hashing it again here means a leaked database cannot be replayed as a
login.
"""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

hasher = PasswordHasher()


def hash_auth_proof(auth_proof_b64: str) -> str:
    return hasher.hash(auth_proof_b64)


def verify_auth_proof(auth_proof_b64: str, hashed_auth_proof: str) -> bool:
    try:
        return hasher.verify(hashed_auth_proof, auth_proof_b64)
    except (VerificationError, InvalidHashError):
        return False
