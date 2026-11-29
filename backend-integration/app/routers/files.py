"""Encrypted file storage. The server never decrypts anything."""

import os

import aiofiles
from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile, status
from fastapi import File as FastAPIFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import File, Share
from app.routers.access import owned_file, readable_file
from app.schemas.auth import TokenData
from app.schemas.files import (
    FileDeleteResponse,
    FileDetailResponse,
    FileListItem,
    FileListResponse,
    FileUploadResponse,
)
from app.storage import ciphertext_path, remove_quietly
from app.utils.jwt_utils import get_current_user

router = APIRouter(prefix="/files", tags=["files"])

CHUNK_SIZE = 64 * 1024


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
    content = await ciphertext.read()
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File size exceeds maximum of {settings.MAX_FILE_SIZE} bytes",
        )

    new_file = File(
        owner_id=current_user.user_id,
        encrypted_metadata=encryptedMetadata,
        wrapped_key=wrappedKey,
        size_bytes=sizeBytes,
        ciphertext_path="",
    )
    db.add(new_file)
    db.commit()

    path = ciphertext_path(new_file.id)
    try:
        async with aiofiles.open(path, "wb") as handle:
            await handle.write(content)
    except OSError:
        db.delete(new_file)
        db.commit()
        raise HTTPException(status_code=500, detail="Failed to save file.")
    new_file.ciphertext_path = str(path)
    db.commit()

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


@router.delete("/{file_id}", response_model=FileDeleteResponse)
def delete_file(
    file_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    file = owned_file(db, file_id, current_user.user_id, "delete this file")
    path = file.ciphertext_path
    db.delete(file)  # cascades to shares
    db.commit()
    remove_quietly(path)
    return FileDeleteResponse()
