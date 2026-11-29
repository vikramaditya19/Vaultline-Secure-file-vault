"""Ciphertext files on local disk."""

from pathlib import Path

from app.config import settings


def ciphertext_path(file_id: str) -> Path:
    return settings.UPLOAD_DIR / f"{file_id}.enc"


def remove_quietly(path: str | Path) -> None:
    """Delete a ciphertext file. A leftover file is unreadable, so only log failures."""
    try:
        Path(path).unlink(missing_ok=True)
    except OSError as exc:
        print(f"Warning: could not delete {path}: {exc}")
