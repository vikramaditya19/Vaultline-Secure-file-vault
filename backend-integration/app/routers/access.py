"""Who may see or change a file. Every file route goes through here."""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import File, Share

NOT_FOUND = "File not found."


def readable_file(db: Session, file_id: str, user_id: str) -> tuple[File, str]:
    """Return the file and the caller's wrapped key.

    Users without access get 404, so they cannot tell whether the file exists.
    """
    file = db.get(File, file_id)
    if file:
        if file.owner_id == user_id:
            return file, file.wrapped_key
        share = db.get(Share, (file_id, user_id))
        if share:
            return file, share.wrapped_key_for_recipient
    raise HTTPException(status_code=404, detail=NOT_FOUND)


def owned_file(db: Session, file_id: str, user_id: str, action: str) -> File:
    file = db.get(File, file_id)
    if not file:
        raise HTTPException(status_code=404, detail=NOT_FOUND)
    if file.owner_id != user_id:
        raise HTTPException(status_code=403, detail=f"Only the file owner can {action}.")
    return file
