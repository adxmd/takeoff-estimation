from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt

from app.core import auth
from app.core.errors import AppError


def _make_token(subject: str, secret: str) -> str:
    now = datetime.now(tz=timezone.utc)
    payload = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=10)).timestamp()),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


@pytest.mark.asyncio
async def test_auth_falls_back_to_local_jwt_when_provider_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    secret = "test-secret"
    token = _make_token(subject="user-123", secret=secret)

    monkeypatch.setattr(auth.settings, "supabase_jwt_secret", secret)

    async def _fake_verify(_: str) -> str | None:
        return None

    monkeypatch.setattr(auth, "_verify_token_with_supabase", _fake_verify)

    ctx = await auth.get_auth_context(authorization=f"Bearer {token}")
    assert ctx.user_id == "user-123"


@pytest.mark.asyncio
async def test_auth_uses_provider_subject_when_provider_available(monkeypatch: pytest.MonkeyPatch) -> None:
    token = "provider-validated-token"

    # Intentionally invalid local secret to ensure local decode is not required
    # when provider validation succeeds.
    monkeypatch.setattr(auth.settings, "supabase_jwt_secret", "not-used")

    async def _fake_verify(_: str) -> str | None:
        return "user-999"

    monkeypatch.setattr(auth, "_verify_token_with_supabase", _fake_verify)
    ctx = await auth.get_auth_context(authorization=f"Bearer {token}")
    assert ctx.user_id == "user-999"


@pytest.mark.asyncio
async def test_auth_returns_503_when_provider_unavailable_and_no_local_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    token = "token-without-local-verification"
    monkeypatch.setattr(auth.settings, "supabase_jwt_secret", "")

    async def _fake_verify(_: str) -> str | None:
        return None

    monkeypatch.setattr(auth, "_verify_token_with_supabase", _fake_verify)

    with pytest.raises(AppError) as exc:
        await auth.get_auth_context(authorization=f"Bearer {token}")

    assert exc.value.status_code == 503
    assert exc.value.code == "AUTH_PROVIDER_UNAVAILABLE"
