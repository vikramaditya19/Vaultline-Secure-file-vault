import json
import os
import shutil
from pathlib import Path

import pytest

TEST_DB = Path(__file__).resolve().parent / "vaultline-test.db"
TEST_UPLOADS = Path(__file__).resolve().parent / "uploads"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["SECRET_KEY"] = "test-only-secret"
os.environ["UPLOAD_DIR"] = str(TEST_UPLOADS)

from app.config import Settings, settings
from app.database import SessionLocal, engine
from app.main import app
from app.models import Base, User
from app.rate_limit import SlidingWindowLimiter, limiter
from app.utils.auth_utils import verify_auth_proof
from fastapi.testclient import TestClient


def register_payload(email="owner@example.com"):
    return {
        "email": email,
        "authProofB64": "cHJvb2Yt" * 8,
        "publicKeyB64": "cHVibGljLWtleQ==" * 10,
        "wrappedPrivateKeyB64": "d3JhcHBlZC1wcml2YXRlLWtleQ==" * 8,
        "saltB64": "c2FsdC1mb3ItdGVzdA==",
    }


def setup_function():
    limiter.reset()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module():
    engine.dispose()
    TEST_DB.unlink(missing_ok=True)
    shutil.rmtree(TEST_UPLOADS, ignore_errors=True)


def test_registration_salt_survives_and_login_returns_real_jwt():
    with TestClient(app) as client:
        payload = register_payload()
        registered = client.post("/api/auth/register", json=payload)
        assert registered.status_code == 201
        assert registered.json()["salt"] == payload["saltB64"]

        salt = client.post("/api/auth/fetch-salt", json={"email": payload["email"]})
        assert salt.json() == {"salt": payload["saltB64"]}

        login = client.post("/api/auth/login", json={"email": payload["email"], "authProofB64": payload["authProofB64"]})
        assert login.status_code == 200
        token = login.json()["token"]
        assert token.count(".") == 2
        me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200

        second_login = client.post(
            "/api/auth/login",
            json={"email": payload["email"].upper(), "authProofB64": payload["authProofB64"]},
        )
        assert second_login.status_code == 200
        assert second_login.json()["wrappedPrivateKeyB64"] == payload["wrappedPrivateKeyB64"]

        wrong_password = client.post(
            "/api/auth/login",
            json={"email": payload["email"], "authProofB64": "d3JvbmctcHJvb2Yt" * 8},
        )
        assert wrong_password.status_code == 401


def test_production_refuses_shared_or_short_jwt_secrets():
    with pytest.raises(ValueError, match="SECRET_KEY"):
        Settings(ENVIRONMENT="production", SECRET_KEY="vaultline-development-key-change-before-production")
    with pytest.raises(ValueError, match="32 characters"):
        Settings(ENVIRONMENT="production", SECRET_KEY="too-short")


def test_authenticated_file_lifecycle():
    with TestClient(app) as client:
        auth = client.post("/api/auth/register", json=register_payload()).json()
        headers = {"Authorization": f"Bearer {auth['token']}"}
        uploaded = client.post(
            "/api/files/upload",
            headers=headers,
            files={"ciphertext": ("vaultline.enc", b"encrypted bytes", "application/octet-stream")},
            data={"encryptedMetadata": "ZW5jcnlwdGVkLW1ldGFkYXRh", "wrappedKey": "d3JhcHBlZC1rZXk=", "sizeBytes": "15"},
        )
        assert uploaded.status_code == 201
        file_id = uploaded.json()["id"]
        listed = client.get("/api/files", headers=headers)
        assert listed.status_code == 200
        assert listed.json()["files"][0]["id"] == file_id
        # Timestamps must say they are UTC or the browser shifts them by the local offset.
        assert listed.json()["files"][0]["createdAt"].endswith(("Z", "+00:00"))
        downloaded = client.get(f"/api/files/{file_id}/download", headers=headers)
        assert downloaded.content == b"encrypted bytes"
        assert downloaded.headers["x-wrapped-key"] == "d3JhcHBlZC1rZXk="
        assert client.delete(f"/api/files/{file_id}", headers=headers).status_code == 200


def test_owner_can_share_and_revoke_recipient_access():
    with TestClient(app) as client:
        owner = client.post("/api/auth/register", json=register_payload()).json()
        recipient_payload = register_payload("recipient@example.com")
        recipient = client.post("/api/auth/register", json=recipient_payload).json()
        owner_headers = {"Authorization": f"Bearer {owner['token']}"}
        recipient_headers = {"Authorization": f"Bearer {recipient['token']}"}
        uploaded = client.post(
            "/api/files/upload",
            headers=owner_headers,
            files={"ciphertext": ("vaultline.enc", b"shared encrypted bytes", "application/octet-stream")},
            data={"encryptedMetadata": "ZW5jcnlwdGVkLW1ldGFkYXRh", "wrappedKey": "b3duZXIta2V5", "sizeBytes": "22"},
        ).json()
        file_id = uploaded["id"]
        assert client.get(f"/api/files/{file_id}/download", headers=recipient_headers).status_code == 404
        share = client.post("/api/sharing/share", headers=owner_headers, json={
            "fileId": file_id,
            "recipientEmail": "RECIPIENT@EXAMPLE.COM",
            "wrappedKeyForRecipient": "cmVjaXBpZW50LXdyYXBwZWQta2V5" * 5,
        })
        assert share.status_code == 201
        assert client.get(f"/api/files/{file_id}/download", headers=recipient_headers).status_code == 200
        shared_with_me = client.get("/api/sharing/shared-with-me", headers=recipient_headers)
        assert shared_with_me.status_code == 200
        assert shared_with_me.json()["files"][0]["fileId"] == file_id
        assert shared_with_me.json()["files"][0]["ownerEmail"] == "owner@example.com"
        assert client.get(f"/api/sharing/file/{file_id}", headers=recipient_headers).status_code == 403
        assert client.delete(f"/api/files/{file_id}", headers=recipient_headers).status_code == 403
        listed = client.get(f"/api/sharing/file/{file_id}", headers=owner_headers).json()
        assert listed["shares"][0]["recipientEmail"] == recipient_payload["email"]
        revoked = client.request("DELETE", "/api/sharing/revoke", headers=owner_headers, json={
            "fileId": file_id, "recipientEmail": "Recipient@Example.com"
        })
        assert revoked.status_code == 200
        assert client.get(f"/api/files/{file_id}/download", headers=recipient_headers).status_code == 404


def test_hashes_written_by_the_previous_library_still_verify():
    stored = "$argon2id$v=19$m=65536,t=3,p=4$G0OoNYaQUsrZu7eWEkIIIQ$YPuBHZ+Z2w+z6QZIIyFbM0gBgjYr31hmQjESlwzeHp8"
    assert verify_auth_proof("sample-proof-for-compat-test", stored)
    assert not verify_auth_proof("a-different-proof", stored)
    assert not verify_auth_proof("sample-proof-for-compat-test", "not-a-hash")


def test_repeated_login_attempts_are_rate_limited():
    with TestClient(app) as client:
        client.post("/api/auth/register", json=register_payload())
        guess = {"email": "owner@example.com", "authProofB64": "d3JvbmctcHJvb2Yt" * 8}
        statuses = [client.post("/api/auth/login", json=guess).status_code for _ in range(10)]
        assert statuses == [401] * 10
        blocked = client.post("/api/auth/login", json=guess)
        assert blocked.status_code == 429
        assert int(blocked.headers["retry-after"]) > 0
        # Changing the letter case does not buy more attempts.
        assert client.post("/api/auth/login", json={**guess, "email": "OWNER@example.com"}).status_code == 429


def test_rate_limit_window_slides():
    now = [0.0]
    window = SlidingWindowLimiter(clock=lambda: now[0])
    assert [window.hit("k", 2, 60) for _ in range(2)] == [0, 0]
    assert window.hit("k", 2, 60) == 60
    now[0] = 61.0
    assert window.hit("k", 2, 60) == 0


def test_tokens_die_with_the_credential_or_the_account():
    with TestClient(app) as client:
        auth = client.post("/api/auth/register", json=register_payload()).json()
        headers = {"Authorization": f"Bearer {auth['token']}"}
        assert client.get("/api/files", headers=headers).status_code == 200

        with SessionLocal() as db:
            db.get(User, auth["user"]["id"]).hashed_auth_proof = "replaced"
            db.commit()
        assert client.get("/api/files", headers=headers).status_code == 401

        with SessionLocal() as db:
            db.delete(db.get(User, auth["user"]["id"]))
            db.commit()
        assert client.get("/api/files", headers=headers).status_code == 401


def test_oversized_upload_is_rejected_and_leaves_nothing_behind(monkeypatch):
    monkeypatch.setattr(settings, "MAX_FILE_SIZE", 100_000)
    with TestClient(app) as client:
        auth = client.post("/api/auth/register", json=register_payload()).json()
        headers = {"Authorization": f"Bearer {auth['token']}"}
        before = set(settings.UPLOAD_DIR.iterdir())
        response = client.post(
            "/api/files/upload",
            headers=headers,
            files={"ciphertext": ("vaultline.enc", b"x" * 200_000, "application/octet-stream")},
            data={"encryptedMetadata": "ZW5jcnlwdGVkLW1ldGFkYXRh", "wrappedKey": "d3JhcHBlZC1rZXk=", "sizeBytes": "200000"},
        )
        assert response.status_code == 413
        assert set(settings.UPLOAD_DIR.iterdir()) == before
        assert client.get("/api/files", headers=headers).json()["files"] == []


def test_password_change_replaces_the_credential_and_ends_old_sessions():
    with TestClient(app) as client:
        payload = register_payload()
        auth = client.post("/api/auth/register", json=payload).json()
        old_headers = {"Authorization": f"Bearer {auth['token']}"}
        change = {
            "currentAuthProofB64": payload["authProofB64"],
            "newAuthProofB64": "bmV3LXByb29m" * 8,
            "newSaltB64": "bmV3LXNhbHQtdmFsdWU=",
            "newWrappedPrivateKeyB64": "bmV3LXdyYXBwZWQta2V5" * 8,
        }

        wrong = {**change, "currentAuthProofB64": "d3JvbmctcHJvb2Yt" * 8}
        assert client.post("/api/auth/change-password", headers=old_headers, json=wrong).status_code == 403
        assert client.get("/api/auth/me", headers=old_headers).status_code == 200

        changed = client.post("/api/auth/change-password", headers=old_headers, json=change)
        assert changed.status_code == 200
        assert client.get("/api/auth/me", headers=old_headers).status_code == 401
        new_headers = {"Authorization": f"Bearer {changed.json()['token']}"}
        assert client.get("/api/auth/me", headers=new_headers).status_code == 200

        email = payload["email"]
        assert client.post("/api/auth/fetch-salt", json={"email": email}).json()["salt"] == change["newSaltB64"]
        old_login = {"email": email, "authProofB64": payload["authProofB64"]}
        assert client.post("/api/auth/login", json=old_login).status_code == 401
        new_login = client.post("/api/auth/login", json={"email": email, "authProofB64": change["newAuthProofB64"]})
        assert new_login.json()["wrappedPrivateKeyB64"] == change["newWrappedPrivateKeyB64"]


def upload(client, headers, content=b"encrypted bytes", wrapped_key="b3duZXIta2V5"):
    response = client.post(
        "/api/files/upload",
        headers=headers,
        files={"ciphertext": ("vaultline.enc", content, "application/octet-stream")},
        data={"encryptedMetadata": "ZW5jcnlwdGVkLW1ldGFkYXRh", "wrappedKey": wrapped_key, "sizeBytes": str(len(content))},
    )
    assert response.status_code == 201
    return response.json()["id"]


def sign_up(client, email):
    session = client.post("/api/auth/register", json=register_payload(email)).json()
    return {"Authorization": f"Bearer {session['token']}"}


def share_with(client, headers, file_id, email):
    response = client.post("/api/sharing/share", headers=headers, json={
        "fileId": file_id, "recipientEmail": email, "wrappedKeyForRecipient": "d3JhcHBlZC1rZXk=" * 8,
    })
    assert response.status_code == 201


def actions(client, headers):
    return [event["action"] for event in client.get("/api/activity", headers=headers).json()["events"]]


def test_activity_feed_records_file_events_for_the_people_involved():
    with TestClient(app) as client:
        owner = sign_up(client, "owner@example.com")
        friend = sign_up(client, "friend@example.com")
        stranger = sign_up(client, "stranger@example.com")
        file_id = upload(client, owner)
        share_with(client, owner, file_id, "friend@example.com")
        assert client.get(f"/api/files/{file_id}/download", headers=friend).status_code == 200
        assert client.delete(f"/api/files/{file_id}", headers=owner).status_code == 200

        assert actions(client, owner) == [
            "file.deleted", "file.downloaded", "file.shared", "file.uploaded", "account.created",
        ]
        assert actions(client, friend) == ["file.deleted", "file.downloaded", "file.shared", "account.created"]
        assert actions(client, stranger) == ["account.created"]
        assert client.get("/api/activity").status_code in (401, 403)
        newest = client.get("/api/activity?limit=1", headers=owner).json()["events"]
        assert len(newest) == 1 and newest[0]["fileId"] == file_id


def test_failed_sign_in_shows_up_for_the_account_owner():
    with TestClient(app) as client:
        owner = sign_up(client, "owner@example.com")
        client.post("/api/auth/login", json={"email": "owner@example.com", "authProofB64": "d3JvbmctcHJvb2Yt" * 8})
        assert actions(client, owner)[0] == "account.sign_in_failed"


def rotate(client, headers, file_id, keep, revoke=None, content=b"re-encrypted bytes"):
    data = {
        "encryptedMetadata": "bmV3LW1ldGFkYXRh",
        "wrappedKey": "bmV3LW93bmVyLWtleQ==",
        "recipients": json.dumps([{"email": email, "wrappedKey": "bmV3LXdyYXBwZWQ=" * 8} for email in keep]),
    }
    if revoke:
        data["revokeEmail"] = revoke
    return client.post(
        f"/api/files/{file_id}/rotate",
        headers=headers,
        files={"ciphertext": ("vaultline.enc", content, "application/octet-stream")},
        data=data,
    )


def test_rotation_revokes_one_recipient_and_rekeys_the_rest():
    with TestClient(app) as client:
        owner = sign_up(client, "owner@example.com")
        kept = sign_up(client, "kept@example.com")
        removed = sign_up(client, "removed@example.com")
        file_id = upload(client, owner)
        share_with(client, owner, file_id, "kept@example.com")
        share_with(client, owner, file_id, "removed@example.com")
        stored = set(settings.UPLOAD_DIR.iterdir())

        response = rotate(client, owner, file_id, keep=["kept@example.com"], revoke="Removed@Example.com")
        assert response.status_code == 200
        assert response.json()["sharedWithCount"] == 1

        assert client.get(f"/api/files/{file_id}/download", headers=removed).status_code == 404
        download = client.get(f"/api/files/{file_id}/download", headers=kept)
        assert download.content == b"re-encrypted bytes"
        assert download.headers["x-wrapped-key"] == "bmV3LXdyYXBwZWQ=" * 8
        assert download.headers["x-encrypted-metadata"] == "bmV3LW1ldGFkYXRh"
        # The old ciphertext is gone: one file out, one file in.
        after = set(settings.UPLOAD_DIR.iterdir())
        assert len(after) == len(stored) and after != stored
        assert "file.key_rotated" in actions(client, kept)
        assert "file.key_rotated" not in actions(client, removed)


def test_rotation_must_cover_every_remaining_recipient():
    with TestClient(app) as client:
        owner = sign_up(client, "owner@example.com")
        friend = sign_up(client, "friend@example.com")
        file_id = upload(client, owner)
        share_with(client, owner, file_id, "friend@example.com")
        stored = set(settings.UPLOAD_DIR.iterdir())

        assert rotate(client, owner, file_id, keep=[]).status_code == 409
        assert rotate(client, owner, file_id, keep=["friend@example.com", "owner@example.com"]).status_code == 409
        assert rotate(client, owner, file_id, keep=["friend@example.com"] * 2).status_code == 409
        assert rotate(client, owner, file_id, keep=[], revoke="nobody@example.com").status_code == 404
        assert rotate(client, friend, file_id, keep=["friend@example.com"]).status_code == 403

        assert set(settings.UPLOAD_DIR.iterdir()) == stored
        assert client.get(f"/api/files/{file_id}/download", headers=friend).content == b"encrypted bytes"


def test_request_with_an_oversized_declared_length_is_refused_early(monkeypatch):
    monkeypatch.setattr(settings, "MAX_FILE_SIZE", 1000)
    with TestClient(app) as client:
        # No token: a 413 rather than 401 shows the request never reached the route.
        response = client.post("/api/files/upload", content=b"x" * 2_000_000)
        assert response.status_code == 413
        assert response.json()["detail"] == "Request is too large."
