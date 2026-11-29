"""The signed-in user's activity feed."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActivityEvent
from app.schemas.activity import ActivityResponse
from app.schemas.auth import TokenData
from app.utils.jwt_utils import get_current_user

router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("", response_model=ActivityResponse)
def list_activity(
    limit: int = Query(50, ge=1, le=200),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    events = (
        db.query(ActivityEvent)
        .filter(ActivityEvent.user_id == current_user.user_id)
        .order_by(ActivityEvent.id.desc())
        .limit(limit)
        .all()
    )
    return {
        "events": [
            {
                "id": event.id,
                "action": event.action,
                "actorEmail": event.actor_email,
                "targetEmail": event.target_email,
                "fileId": event.file_id,
                "createdAt": event.created_at,
            }
            for event in events
        ]
    }
