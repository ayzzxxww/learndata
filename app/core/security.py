"""Argon2id passwords and signed, expiring JWT access tokens."""
import os
from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()
DUMMY_HASH = password_hasher.hash("dummy-password-not-an-account")
ISSUER = "learndata"
AUDIENCE = "learndata-api"

def secret_key():
    secret = os.getenv("JWT_SECRET_KEY", "")
    if len(secret.encode()) < 32 or secret == "CHANGE_ME_TO_A_RANDOM_SECRET_AT_LEAST_32_BYTES":
        raise RuntimeError("Set JWT_SECRET_KEY to a random secret of at least 32 bytes in .env")
    return secret

def token_minutes():
    minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    if not 1 <= minutes <= 1440:
        raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be between 1 and 1440")
    return minutes

def create_token(user_id):
    now = datetime.now(timezone.utc)
    seconds = token_minutes() * 60
    token = jwt.encode({"sub": str(user_id), "iat": now, "exp": now + timedelta(seconds=seconds),
                        "iss": ISSUER, "aud": AUDIENCE}, secret_key(), algorithm="HS256")
    return {"access_token": token, "token_type": "bearer", "expires_in": seconds}

def decode_token(token):
    claims = jwt.decode(token, secret_key(), algorithms=["HS256"], audience=AUDIENCE,
                        issuer=ISSUER, options={"require": ["sub", "exp", "iat", "iss", "aud"]})
    if not isinstance(claims["sub"], str) or not claims["sub"].isdigit() or int(claims["sub"]) < 1:
        raise jwt.InvalidTokenError("Invalid subject")
    return int(claims["sub"])
