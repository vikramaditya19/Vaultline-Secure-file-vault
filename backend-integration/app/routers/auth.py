"""Registration, login and public-key lookup."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.activity import record
from app.database import get_db
from app.models import User
from app.rate_limit import enforce_auth_limit
from app.schemas.auth import (
    ChangePasswordRequest,
    FetchSaltRequest,
    FetchSaltResponse,
    LoginRequest,
    LogoutResponse,
    LookupPublicKeyRequest,
    LookupPublicKeyResponse,
    RegisterRequest,
    SessionResponse,
    TokenData,
    UserPublic,
)
from app.utils.auth_utils import hash_auth_proof, verify_auth_proof
from app.utils.jwt_utils import create_access_token, get_current_user

router = APIRouter(prefix="/auth", tags=["authentication"])


def normalized_email(email: str) -> str:
    return email.strip().lower()


def find_user(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == normalized_email(email)).first()


def session_response(user: User) -> SessionResponse:
    return SessionResponse(
        user=UserPublic(id=user.id, email=user.email),
        token=create_access_token(user),
        wrappedPrivateKeyB64=user.wrapped_private_key,
        salt=user.salt,
    )


@router.post("/register", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
def register_user(body: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    enforce_auth_limit(request, "register", body.email)
    if find_user(db, body.email):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    # The salt must be stored exactly as sent. Replacing it breaks every later login.
    user = User(
        email=normalized_email(body.email),
        hashed_auth_proof=hash_auth_proof(body.authProofB64),
        salt=body.saltB64,
        public_key=body.publicKeyB64,
        wrapped_private_key=body.wrappedPrivateKeyB64,
    )
    db.add(user)
    db.flush()  # assigns the ID the log entry needs
    record(db, "account.created", user.email, {user.id})
    db.commit()
    return session_response(user)


@router.post("/fetch-salt", response_model=FetchSaltResponse)
def fetch_salt(body: FetchSaltRequest, request: Request, db: Session = Depends(get_db)):
    enforce_auth_limit(request, "fetch-salt", body.email)
    user = find_user(db, body.email)
    if not user:
        raise HTTPException(status_code=404, detail="No account found for this email.")
    return FetchSaltResponse(salt=user.salt)


@router.post("/login", response_model=SessionResponse)
def login_user(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    enforce_auth_limit(request, "login", body.email)
    user = find_user(db, body.email)
    if not user or not verify_auth_proof(body.authProofB64, user.hashed_auth_proof):
        if user:
            record(db, "account.sign_in_failed", "unknown", {user.id}, target_email=user.email)
            db.commit()
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    record(db, "account.signed_in", user.email, {user.id})
    db.commit()
    return session_response(user)


@router.post("/change-password", response_model=SessionResponse)
def change_password(
    body: ChangePasswordRequest,
    request: Request,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_auth_limit(request, "change-password", current_user.email)
    user = db.get(User, current_user.user_id)
    # 403, not 401: the session is fine, the confirmation is wrong.
    if not verify_auth_proof(body.currentAuthProofB64, user.hashed_auth_proof):
        raise HTTPException(status_code=403, detail="Current password is incorrect.")
    user.hashed_auth_proof = hash_auth_proof(body.newAuthProofB64)
    user.salt = body.newSaltB64
    user.wrapped_private_key = body.newWrappedPrivateKeyB64
    record(db, "account.password_changed", user.email, {user.id})
    db.commit()
    # Every older token is now rejected, so hand back a new one.
    return session_response(user)


@router.post("/logout", response_model=LogoutResponse)
def logout_user(_current_user: TokenData = Depends(get_current_user)):
    # The token is discarded by the browser; the server keeps no session.
    return LogoutResponse()


@router.post("/lookup-public-key", response_model=LookupPublicKeyResponse)
def lookup_public_key(
    body: LookupPublicKeyRequest,
    _current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = find_user(db, body.email)
    if not user:
        raise HTTPException(status_code=404, detail="No user found with that email.")
    return LookupPublicKeyResponse(userId=user.id, email=user.email, publicKeyB64=user.public_key)


@router.get("/me", response_model=UserPublic)
def current_user_profile(current_user: TokenData = Depends(get_current_user)):
    return UserPublic(id=current_user.user_id, email=current_user.email)
