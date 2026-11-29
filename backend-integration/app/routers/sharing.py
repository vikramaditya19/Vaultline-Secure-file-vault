"""Granting and revoking access. Only wrapped keys pass through."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.activity import record
from app.database import get_db
from app.models import File, Share, User
from app.routers.access import owned_file
from app.routers.auth import find_user
from app.schemas.auth import TokenData
from app.schemas.sharing import (
    ListSharesResponse,
    RevokeShareRequest,
    RevokeShareResponse,
    ShareFileRequest,
    ShareFileResponse,
    SharedWithMeResponse,
)
from app.utils.jwt_utils import get_current_user

router = APIRouter(prefix="/sharing", tags=["sharing"])


def find_recipient(db: Session, email: str) -> User:
    recipient = find_user(db, email)
    if not recipient:
        raise HTTPException(status_code=404, detail=f"No user found with email: {email.strip().lower()}")
    return recipient


@router.post("/share", response_model=ShareFileResponse, status_code=status.HTTP_201_CREATED)
def share_file(
    body: ShareFileRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    owned_file(db, body.fileId, current_user.user_id, "share this file")
    recipient = find_recipient(db, body.recipientEmail)
    if recipient.id == current_user.user_id:
        raise HTTPException(status_code=400, detail="Cannot share a file with yourself.")
    if db.get(Share, (body.fileId, recipient.id)):
        raise HTTPException(status_code=409, detail=f"File is already shared with {recipient.email}")

    share = Share(
        file_id=body.fileId,
        recipient_id=recipient.id,
        wrapped_key_for_recipient=body.wrappedKeyForRecipient,
    )
    db.add(share)
    record(db, "file.shared", current_user.email, {current_user.user_id, recipient.id}, body.fileId, recipient.email)
    db.commit()
    return ShareFileResponse(
        message=f"File shared successfully with {recipient.email}",
        recipientId=recipient.id,
        sharedAt=share.shared_at,
    )


@router.get("/file/{file_id}", response_model=ListSharesResponse)
def list_shares(
    file_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    owned_file(db, file_id, current_user.user_id, "view the share list")
    rows = (
        db.query(Share, User.email)
        .join(User, User.id == Share.recipient_id)
        .filter(Share.file_id == file_id)
        .order_by(Share.shared_at)
        .all()
    )
    shares = [
        {"recipientId": share.recipient_id, "recipientEmail": email, "sharedAt": share.shared_at}
        for share, email in rows
    ]
    return {"fileId": file_id, "shares": shares}


@router.delete("/revoke", response_model=RevokeShareResponse)
def revoke_share(
    body: RevokeShareRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove future access. This does not change the file key."""
    owned_file(db, body.fileId, current_user.user_id, "revoke shares")
    recipient = find_recipient(db, body.recipientEmail)
    share = db.get(Share, (body.fileId, recipient.id))
    if not share:
        raise HTTPException(status_code=404, detail=f"File is not shared with {recipient.email}")
    db.delete(share)
    record(db, "file.revoked", current_user.email, {current_user.user_id, recipient.id}, body.fileId, recipient.email)
    db.commit()
    return RevokeShareResponse(message=f"Access revoked for {recipient.email}")


@router.get("/shared-with-me", response_model=SharedWithMeResponse)
def get_shared_with_me(current_user: TokenData = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(Share, File, User.email)
        .join(File, File.id == Share.file_id)
        .join(User, User.id == File.owner_id)
        .filter(Share.recipient_id == current_user.user_id)
        .order_by(Share.shared_at.desc())
        .all()
    )
    files = [
        {
            "fileId": file.id,
            "ownerId": file.owner_id,
            "ownerEmail": owner_email,
            "encryptedMetadataB64": file.encrypted_metadata,
            "wrappedKeyB64": share.wrapped_key_for_recipient,
            "sizeBytes": file.size_bytes,
            "sharedAt": share.shared_at,
        }
        for share, file, owner_email in rows
    ]
    return {"files": files}
