"""Encrypted file storage. The server never decrypts anything."""

import os

import aiofiles
from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile, status
from fastapi import File as FastAPIFile
from fastapi.responses import StreamingResponse
from pydantic import TypeAdapter, ValidationError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.activity import record
from app.database import get_db
from app.models import File, Share, User, generate_uuid, utc_now
from app.routers.access import owned_file, readable_file
from app.schemas.auth import TokenData
from app.schemas.files import (
    FileDeleteResponse,
    FileDetailResponse,
    FileListItem,
    FileListResponse,
    FileUploadResponse,
    RotatedEnvelope,
)
from app.storage import CHUNK_SIZE, remove_quietly, save_upload
from app.utils.jwt_utils import get_current_user

router = APIRouter(prefix="/files", tags=["files"])
envelope_list = TypeAdapter(list[RotatedEnvelope])


def list_item(file: File, user_id: str, wrapped_key: str) -> dict:
    return {
        "id": file.id,
        "ownerId": file.owner_id,
        "isOwner": file.owner_id == user_id,
        "encryptedMetadataB64": file.encrypted_metadata,
        "wrappedKeyB64": wrapped_key,
        "sizeBytes": file.size_bytes,
        "createdAt": file.created_at,
    }


@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    ciphertext: UploadFile = FastAPIFile(...),
    encryptedMetadata: str = Form(...),
    wrappedKey: str = Form(...),
    sizeBytes: int = Form(..., ge=0),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    path = await save_upload(ciphertext)
    new_file = File(
        id=generate_uuid(),
        owner_id=current_user.user_id,
        encrypted_metadata=encryptedMetadata,
        wrapped_key=wrappedKey,
        size_bytes=sizeBytes,
        ciphertext_path=str(path),
    )
    try:
        db.add(new_file)
        record(db, "file.uploaded", current_user.email, {current_user.user_id}, new_file.id)
        db.commit()
    except SQLAlchemyError:
        remove_quietly(path)
        raise

    return FileUploadResponse(id=new_file.id, sizeBytes=new_file.size_bytes, createdAt=new_file.created_at)


@router.get("", response_model=FileListResponse)
def list_files(current_user: TokenData = Depends(get_current_user), db: Session = Depends(get_db)):
    """Files the caller owns plus files shared with them, newest first."""
    user_id = current_user.user_id
    owned = db.query(File).filter(File.owner_id == user_id).all()
    shared = (
        db.query(File, Share.wrapped_key_for_recipient)
        .join(Share, Share.file_id == File.id)
        .filter(Share.recipient_id == user_id)
        .all()
    )
    items = [list_item(file, user_id, file.wrapped_key) for file in owned]
    items += [list_item(file, user_id, wrapped_key) for file, wrapped_key in shared]
    items.sort(key=lambda item: item["createdAt"], reverse=True)
    return {"files": items}


@router.get("/{file_id}", response_model=FileDetailResponse)
def get_file_detail(
    file_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    file, wrapped_key = readable_file(db, file_id, current_user.user_id)
    share_count = db.query(Share).filter(Share.file_id == file_id).count()
    return {**list_item(file, current_user.user_id, wrapped_key), "sharedWithCount": share_count}


@router.get("/{file_id}/download")
async def download_file(
    file_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Stream the ciphertext. The envelope travels in response headers."""
    file, wrapped_key = readable_file(db, file_id, current_user.user_id)
    path = file.ciphertext_path
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File content not found on disk.")
    record(db, "file.downloaded", current_user.email, {file.owner_id, current_user.user_id}, file.id)
    db.commit()

    async def stream():
        async with aiofiles.open(path, "rb") as handle:
            while chunk := await handle.read(CHUNK_SIZE):
                yield chunk

    return StreamingResponse(
        stream(),
        media_type="application/octet-stream",
        headers={
            "X-Encrypted-Metadata": file.encrypted_metadata,
            "X-Wrapped-Key": wrapped_key,
            "X-File-Id": file.id,
            "Content-Disposition": f'attachment; filename="{file.id}.enc"',
        },
    )


@router.post("/{file_id}/rotate", response_model=FileDetailResponse)
async def rotate_file_key(
    file_id: str,
    ciphertext: UploadFile = FastAPIFile(...),
    encryptedMetadata: str = Form(...),
    wrappedKey: str = Form(...),
    recipients: str = Form(..., description="JSON list of {email, wrappedKey}"),
    revokeEmail: str | None = Form(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Replace a file's ciphertext and every envelope, optionally revoking one person.

    The request must cover exactly the people who keep access. Otherwise someone
    would be left holding an envelope for a key that no longer opens the file.
    """
    file = owned_file(db, file_id, current_user.user_id, "change the file key")
    try:
        envelopes = envelope_list.validate_json(recipients)
    except ValidationError:
        raise HTTPException(status_code=422, detail="Invalid recipient list.")
    new_keys = {envelope.email.strip().lower(): envelope.wrappedKey for envelope in envelopes}

    rows = db.query(Share, User.email).join(User, User.id == Share.recipient_id).filter(Share.file_id == file_id)
    shares = {email: share for share, email in rows.all()}
    revoked = None
    if revokeEmail:
        revokeEmail = revokeEmail.strip().lower()
        revoked = shares.pop(revokeEmail, None)
        if not revoked:
            raise HTTPException(status_code=404, detail=f"File is not shared with {revokeEmail}")
    if len(new_keys) != len(envelopes) or set(new_keys) != set(shares):
        raise HTTPException(status_code=409, detail="The share list changed. Reload and try again.")

    new_path = await save_upload(ciphertext)
    old_path = file.ciphertext_path
    try:
        file.ciphertext_path = str(new_path)
        file.encrypted_metadata = encryptedMetadata
        file.wrapped_key = wrappedKey
        file.updated_at = utc_now()
        for email, share in shares.items():
            share.wrapped_key_for_recipient = new_keys[email]
        audience = {file.owner_id, *(share.recipient_id for share in shares.values())}
        if revoked:
            record(db, "file.revoked", current_user.email, {file.owner_id, revoked.recipient_id}, file.id, revokeEmail)
            db.delete(revoked)
        record(db, "file.key_rotated", current_user.email, audience, file.id)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        remove_quietly(new_path)
        raise
    remove_quietly(old_path)
    return {**list_item(file, current_user.user_id, file.wrapped_key), "sharedWithCount": len(shares)}


@router.delete("/{file_id}", response_model=FileDeleteResponse)
def delete_file(
    file_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    file = owned_file(db, file_id, current_user.user_id, "delete this file")
    path = file.ciphertext_path
    audience = {file.owner_id, *(share.recipient_id for share in file.shares)}
    record(db, "file.deleted", current_user.email, audience, file.id)
    db.delete(file)  # cascades to shares
    db.commit()
    remove_quietly(path)
    return FileDeleteResponse()
