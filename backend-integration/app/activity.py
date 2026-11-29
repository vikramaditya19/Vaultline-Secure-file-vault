"""The activity log: who did what to which account or file.

The server only knows IDs and email addresses. Filenames are encrypted, so the
browser fills them in. The log lives on the server, so it helps users spot
misuse of their account but is not evidence against the server itself.
"""

from sqlalchemy.orm import Session

from app.models import ActivityEvent


def record(
    db: Session,
    action: str,
    actor_email: str,
    audience: set[str],
    file_id: str | None = None,
    target_email: str | None = None,
) -> None:
    """Add one event to each user's feed. The caller commits, with its own change."""
    for user_id in audience:
        db.add(
            ActivityEvent(
                user_id=user_id,
                actor_email=actor_email,
                action=action,
                file_id=file_id,
                target_email=target_email,
            )
        )
