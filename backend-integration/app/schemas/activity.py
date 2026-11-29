from datetime import datetime

from pydantic import BaseModel


class ActivityItem(BaseModel):
    id: int
    action: str
    actorEmail: str
    targetEmail: str | None
    fileId: str | None
    createdAt: datetime


class ActivityResponse(BaseModel):
    events: list[ActivityItem]
