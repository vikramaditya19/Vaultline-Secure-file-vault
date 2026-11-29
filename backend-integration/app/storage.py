"""Ciphertext files on local disk."""

import uuid
from pathlib import Path

import aiofiles
from fastapi import HTTPException, UploadFile

from app.config import settings

CHUNK_SIZE = 64 * 1024


async def save_upload(upload: UploadFile) -> Path:
    """Copy an upload to a new ciphertext file, a chunk at a time.

    Stops as soon as the size limit is passed and leaves nothing behind on failure.
    """
    path = settings.UPLOAD_DIR / f"{uuid.uuid4()}.enc"
    received = 0
    try:
        async with aiofiles.open(path, "wb") as handle:
            while chunk := await upload.read(CHUNK_SIZE):
                received += len(chunk)
                if received > settings.MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail=f"File size exceeds maximum of {settings.MAX_FILE_SIZE} bytes",
                    )
                await handle.write(chunk)
    except OSError:
        remove_quietly(path)
        raise HTTPException(status_code=500, detail="Failed to save file.")
    except BaseException:
        remove_quietly(path)
        raise
    return path


def remove_quietly(path: str | Path) -> None:
    """Delete a ciphertext file. A leftover file is unreadable, so only log failures."""
    try:
        Path(path).unlink(missing_ok=True)
    except OSError as exc:
        print(f"Warning: could not delete {path}: {exc}")
