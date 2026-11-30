from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
import os

bearer_scheme = HTTPBearer()

ALGORITHM = "HS256"

# Values that must never be used to sign tokens (old defaults / examples).
_FORBIDDEN_SECRETS = {"SUPER_SECRET_KEY", "your_super_secret_key_change_in_production", "change-me"}


def _load_jwt_secret() -> str:
    """Read JWT_SECRET from the environment and refuse weak or missing values.

    Security fix (SEC-02): the previous code fell back to a hard-coded secret,
    which let anyone forge valid tokens (including role=admin).
    Generate one with:  python -c "import secrets; print(secrets.token_urlsafe(48))"
    """
    secret = os.getenv("JWT_SECRET", "")
    if len(secret) < 32 or secret in _FORBIDDEN_SECRETS:
        raise RuntimeError(
            "JWT_SECRET is missing or too weak (min 32 characters). "
            "Set it in src/.env — see .env.EXMPLE."
        )
    return secret


SECRET_KEY = _load_jwt_secret()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")