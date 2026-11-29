"""Signed access tokens and the dependency that protects routes."""

import hashlib
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User
from app.schemas.auth import TokenData

security = HTTPBearer()


def credential_version(user: User) -> str:
    """Changes whenever the stored credential does, which retires older tokens."""
    return hashlib.sha256(user.hashed_auth_proof.encode()).hexdigest()[:16]


def create_access_token(user: User) -> str:
    claims = {
        "user_id": user.id,
        "email": user.email,
        "ver": credential_version(user),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(claims, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> TokenData:
    invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        claims = jwt.decode(credentials.credentials, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise invalid
    user = db.get(User, claims.get("user_id") or "")
    if not user or claims.get("ver") != credential_version(user):
        raise invalid
    return TokenData(user_id=user.id, email=user.email)
