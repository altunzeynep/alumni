import os
import hmac
import hashlib
import base64
from fastapi import Request, HTTPException, status

AUTH_SECRET = os.getenv("ALUMNI_AUTH_SECRET", "alumni-mvc-secret-key-change-in-prod")
SESSION_COOKIE_NAME = "alumni_session"


def create_session_token(user_id: int, role: str) -> str:
    payload = f"{user_id}:{role}"
    payload_b64 = base64.urlsafe_b64encode(payload.encode("utf-8")).decode("utf-8")
    sig = hmac.new(AUTH_SECRET.encode("utf-8"), payload_b64.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload_b64}.{sig}"


def parse_session_token(token: str | None) -> dict | None:
    if not token or "." not in token:
        return None
    payload_b64, sig = token.rsplit(".", 1)
    expected_sig = hmac.new(AUTH_SECRET.encode("utf-8"), payload_b64.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected_sig):
        return None
    try:
        decoded = base64.urlsafe_b64decode(payload_b64.encode("utf-8")).decode("utf-8")
        user_id_str, role = decoded.split(":", 1)
        return {"user_id": int(user_id_str), "role": role}
    except Exception:
        return None


def get_current_user(request: Request) -> dict | None:
    return getattr(request.state, "user", None)


def require_authenticated(request: Request) -> dict:
    user = get_current_user(request)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required."
        )
    return user


def require_role(required_role: str):
    def _checker(request: Request) -> dict:
        user = require_authenticated(request)
        if user.get("role") != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{required_role}' required."
            )
        return user
    return _checker