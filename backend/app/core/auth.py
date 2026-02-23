import logging
from dataclasses import dataclass
from typing import Any

import httpx
from fastapi import Header
from jose import JWTError, jwt

from app.core.config import settings
from app.core.errors import AppError

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class AuthContext:
    user_id: str
    token: str


def _parse_bearer_token(authorization: str) -> str:
    if not authorization:
        raise AppError(status_code=401, code="UNAUTHORIZED", message="Missing authorization header.")

    parts = authorization.strip().split(" ")
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
        raise AppError(status_code=401, code="UNAUTHORIZED", message="Invalid authorization header.")
    return parts[1]


def _decode_token_hs256(token: str) -> dict[str, Any]:
    try:
        payload = jwt.decode(
            token,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            options={"verify_aud": False},
        )
    except JWTError as exc:
        raise AppError(status_code=401, code="UNAUTHORIZED", message="Invalid token.") from exc

    if not isinstance(payload, dict):
        raise AppError(status_code=401, code="UNAUTHORIZED", message="Invalid token payload.")

    return payload


async def _verify_token_with_supabase(token: str) -> str | None:
    if not settings.supabase_url:
        return None

    candidate_keys = [settings.supabase_service_role_key, settings.supabase_anon_key]
    api_keys = [value for value in candidate_keys if value]
    if not api_keys:
        return None

    endpoint = f"{settings.supabase_url.rstrip('/')}/auth/v1/user"
    seen_unavailable_error = False

    async with httpx.AsyncClient(timeout=10.0) as client:
        for api_key in api_keys:
            try:
                response = await client.get(
                    endpoint,
                    headers={
                        "Authorization": f"Bearer {token}",
                        "apikey": api_key,
                    },
                )
            except httpx.HTTPError as exc:
                seen_unavailable_error = True
                logger.warning("supabase_auth_unavailable", extra={"error": str(exc)})
                continue

            if response.status_code == 200:
                try:
                    payload = response.json()
                except ValueError:
                    logger.warning("supabase_auth_invalid_json")
                    continue

                user_id = payload.get("id")
                if not user_id:
                    logger.warning("supabase_auth_missing_subject")
                    continue
                return str(user_id)

            if response.status_code in {401, 403}:
                message = ""
                try:
                    payload = response.json()
                    if isinstance(payload, dict):
                        raw_message = payload.get("message")
                        if isinstance(raw_message, str):
                            message = raw_message.lower()
                except ValueError:
                    message = ""

                if "api key" in message or "apikey" in message:
                    logger.warning("supabase_auth_invalid_apikey")
                    continue

                raise AppError(status_code=401, code="UNAUTHORIZED", message="Invalid token.")

            logger.warning("supabase_auth_unexpected_status", extra={"status_code": response.status_code})

    if seen_unavailable_error:
        return None
    return None


async def get_auth_context(authorization: str = Header(default="")) -> AuthContext:
    token = _parse_bearer_token(authorization)

    user_id = await _verify_token_with_supabase(token)
    if user_id:
        return AuthContext(user_id=user_id, token=token)

    # Supabase auth API is unavailable or not configured. Fall back to local
    # HS256 verification only when a JWT secret is explicitly configured.
    if settings.supabase_jwt_secret:
        decoded_payload = _decode_token_hs256(token)
        subject = decoded_payload.get("sub")
        if not isinstance(subject, str) or not subject:
            raise AppError(status_code=401, code="UNAUTHORIZED", message="Token missing subject.")
        return AuthContext(user_id=subject, token=token)

    raise AppError(
        status_code=503,
        code="AUTH_PROVIDER_UNAVAILABLE",
        message="Unable to validate token with auth provider.",
    )
