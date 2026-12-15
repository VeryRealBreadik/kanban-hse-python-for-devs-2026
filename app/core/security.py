from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
import jwt
from jwt import InvalidTokenError

from app.core.config import config
from app.dtos.auth import TokensPairDTO


password_hasher = PasswordHasher()


def get_password_hash(plain_password: str) -> str:
    return password_hasher.hash(plain_password)


def verify_password(password_hash: str, plain_password: str) -> bool:
    return password_hasher.verify(password_hash, plain_password)


def create_tokens_pair(account_id: int) -> TokensPairDTO:
    now = datetime.now(tz=timezone.utc)

    access_token_payload = {
        "sub": str(account_id),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=config.app.jwt.jwt_access_token_expire_minutes),
    }
    refresh_token_payload = {
        "sub": str(account_id),
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(minutes=config.app.jwt.jwt_refresh_token_expire_minutes),
    }

    encoded_access_token_payload = jwt.encode(
        access_token_payload,
        config.app.jwt.jwt_secret_key.get_secret_value(),
        algorithm="HS256",
    )
    encoded_refresh_token_payload = jwt.encode(
        refresh_token_payload,
        config.app.jwt.jwt_secret_key.get_secret_value(),
        algorithm="HS256",
    )

    return TokensPairDTO(
        access_token=encoded_access_token_payload,
        refresh_token=encoded_refresh_token_payload,
    )


def decode_token(token: str) -> int:
    payload = jwt.decode(
        token,
        config.app.jwt.jwt_secret_key.get_secret_value(),
        algorithms=["HS256"],
        options={
            "require": ["sub", "type", "iat", "exp"],
        },
    )

    try:
        account_id = int(payload["sub"])
    except (ValueError, TypeError) as e:
        raise InvalidTokenError() from e

    if account_id <= 0:
        raise InvalidTokenError()

    return account_id
