from datetime import datetime

from pydantic import BaseModel


class FileUploadResponse(BaseModel):
    id: str
    sizeBytes: int
    createdAt: datetime


class FileListItem(BaseModel):
    id: str
    ownerId: str
    isOwner: bool
    encryptedMetadataB64: str
    # The file key wrapped for whoever is asking.
    wrappedKeyB64: str
    sizeBytes: int
    createdAt: datetime


class FileListResponse(BaseModel):
    files: list[FileListItem]


class FileDetailResponse(FileListItem):
    sharedWithCount: int


class FileDeleteResponse(BaseModel):
    success: bool = True
    message: str = "File deleted successfully"
