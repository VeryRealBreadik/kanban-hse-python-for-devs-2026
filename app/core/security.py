from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
import jwt
from jwt import InvalidTokenError

from app.core.config import config
from app.dtos.auth import TokensPairDTO


password_hasher = PasswordHasher()


def get_password_hash(plain_password: str) -> str:  # Функция для хэширования пароля
    return password_hasher.hash(plain_password)


def verify_password(
    password_hash: str, plain_password: str
) -> bool:  # Функция для проверки соответствия пароля - данному хэшу
    return password_hasher.verify(password_hash, plain_password)


def create_token_pair(
    account_id: int,
) -> TokensPairDTO:  # Функция для генерации пары access-refresh токенов по id аккаунта
    now = datetime.now(tz=timezone.utc)

    access_token_payload = {
        "sub": str(account_id),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=config.app.jwt.access_token_expire_minutes),
    }
    refresh_token_payload = {
        "sub": str(account_id),
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(minutes=config.app.jwt.refresh_token_expire_minutes),
    }

    encoded_access_token_payload = jwt.encode(
        access_token_payload,
        config.app.jwt.secret_key.get_secret_value(),
        algorithm="HS256",
    )
    encoded_refresh_token_payload = jwt.encode(
        refresh_token_payload,
        config.app.jwt.secret_key.get_secret_value(),
        algorithm="HS256",
    )

    return TokensPairDTO(
        access_token=encoded_access_token_payload,
        refresh_token=encoded_refresh_token_payload,
    )


def decode_token(
    token: str,
) -> int:  # Функция для декодирования токена (access или refresh) и извлечения из него id аккаунта
    payload = jwt.decode(
        token,
        config.app.jwt.secret_key.get_secret_value(),
        algorithms=["HS256"],
        options={
            "require": ["sub", "type", "iat", "exp"],
        },
    )

    try:  # Попытка конвертировать id аккаунта в integer
        account_id = int(payload["sub"])
    except (ValueError, TypeError) as e:
        raise InvalidTokenError() from e

    if account_id <= 0:  # Проверка на невозможное значение id
        raise InvalidTokenError()

    return account_id
