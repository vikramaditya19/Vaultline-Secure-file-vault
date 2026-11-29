from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class ShareFileRequest(BaseModel):
    fileId: str
    recipientEmail: EmailStr
    wrappedKeyForRecipient: str = Field(..., min_length=100, max_length=2048)


class ShareFileResponse(BaseModel):
    success: bool = True
    message: str
    recipientId: str
    sharedAt: datetime


class ShareListItem(BaseModel):
    recipientId: str
    recipientEmail: str
    sharedAt: datetime


class ListSharesResponse(BaseModel):
    fileId: str
    shares: list[ShareListItem]


class RevokeShareRequest(BaseModel):
    fileId: str
    recipientEmail: EmailStr


class RevokeShareResponse(BaseModel):
    success: bool = True
    message: str


class SharedWithMeItem(BaseModel):
    fileId: str
    ownerId: str
    ownerEmail: str
    encryptedMetadataB64: str
    wrappedKeyB64: str
    sizeBytes: int
    sharedAt: datetime


class SharedWithMeResponse(BaseModel):
    files: list[SharedWithMeItem]
