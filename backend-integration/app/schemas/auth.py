from pydantic import BaseModel, EmailStr, Field


class UserPublic(BaseModel):
    id: str
    email: str


class RegisterRequest(BaseModel):
    """Everything here is derived or encrypted in the browser."""

    email: EmailStr
    authProofB64: str = Field(..., min_length=32, max_length=256)
    publicKeyB64: str = Field(..., min_length=100, max_length=2048)
    wrappedPrivateKeyB64: str = Field(..., min_length=100, max_length=8192)
    saltB64: str = Field(..., min_length=16, max_length=64)


class SessionResponse(BaseModel):
    """Returned by register and login: all the browser needs to unlock."""

    user: UserPublic
    token: str
    wrappedPrivateKeyB64: str
    salt: str


class FetchSaltRequest(BaseModel):
    email: EmailStr


class FetchSaltResponse(BaseModel):
    salt: str


class LoginRequest(BaseModel):
    email: EmailStr
    authProofB64: str = Field(..., min_length=32, max_length=256)


class ChangePasswordRequest(BaseModel):
    """The private key is re-encrypted in the browser; the keypair does not change."""

    currentAuthProofB64: str = Field(..., min_length=32, max_length=256)
    newAuthProofB64: str = Field(..., min_length=32, max_length=256)
    newSaltB64: str = Field(..., min_length=16, max_length=64)
    newWrappedPrivateKeyB64: str = Field(..., min_length=100, max_length=8192)


class LogoutResponse(BaseModel):
    success: bool = True


class LookupPublicKeyRequest(BaseModel):
    email: EmailStr


class LookupPublicKeyResponse(BaseModel):
    userId: str
    email: str
    publicKeyB64: str


class TokenData(BaseModel):
    user_id: str
    email: str
