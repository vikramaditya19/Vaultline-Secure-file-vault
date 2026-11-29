"""Database tables. Every sensitive column holds ciphertext or a hash."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.types import TypeDecorator

Base = declarative_base()


class UTCDateTime(TypeDecorator):
    """Timestamps are stored in UTC. SQLite drops the zone, so restore it on read.

    Without the zone the API sends a bare timestamp and the browser reads it as
    local time.
    """

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_result_value(self, value, dialect):
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


def generate_uuid() -> str:
    return str(uuid.uuid4())


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    # Argon2id of the browser-derived auth proof, never of the password itself.
    hashed_auth_proof = Column(String(255), nullable=False)
    # PBKDF2 salt chosen by the browser at registration.
    salt = Column(String(64), nullable=False)
    # RSA-OAEP public key (SPKI, base64).
    public_key = Column(Text, nullable=False)
    # Private key encrypted with the password-derived wrap key.
    wrapped_private_key = Column(Text, nullable=False)
    created_at = Column(UTCDateTime, default=utc_now, nullable=False)
    updated_at = Column(UTCDateTime, default=utc_now, onupdate=utc_now, nullable=False)

    owned_files = relationship("File", back_populates="owner", cascade="all, delete-orphan")
    shared_files = relationship("Share", back_populates="recipient", cascade="all, delete-orphan")
    activity = relationship("ActivityEvent", cascade="all, delete-orphan")


class File(Base):
    __tablename__ = "files"

    id = Column(String, primary_key=True, default=generate_uuid)
    owner_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    ciphertext_path = Column(String(512), nullable=False)
    # Filename, MIME type and size, encrypted with the file key.
    encrypted_metadata = Column(Text, nullable=False)
    # The file key wrapped with the owner's public key.
    wrapped_key = Column(Text, nullable=False)
    # Plaintext size. The server can see this.
    size_bytes = Column(BigInteger, nullable=False)
    created_at = Column(UTCDateTime, default=utc_now, nullable=False)
    updated_at = Column(UTCDateTime, default=utc_now, onupdate=utc_now, nullable=False)

    owner = relationship("User", back_populates="owned_files")
    shares = relationship("Share", back_populates="file", cascade="all, delete-orphan")


class Share(Base):
    """One recipient's access to one file."""

    __tablename__ = "shares"

    file_id = Column(String, ForeignKey("files.id", ondelete="CASCADE"), primary_key=True)
    recipient_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    # The file key wrapped with the recipient's public key.
    wrapped_key_for_recipient = Column(Text, nullable=False)
    shared_at = Column(UTCDateTime, default=utc_now, nullable=False)

    file = relationship("File", back_populates="shares")
    recipient = relationship("User", back_populates="shared_files")


class ActivityEvent(Base):
    """One entry in a user's activity feed."""

    __tablename__ = "activity_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    actor_email = Column(String(255), nullable=False)
    action = Column(String(40), nullable=False)
    # Not a foreign key: the history of a file outlives the file.
    file_id = Column(String, nullable=True)
    target_email = Column(String(255), nullable=True)
    created_at = Column(UTCDateTime, default=utc_now, nullable=False)
