from argon2 import PasswordHasher


password_hasher = PasswordHasher()


def get_password_hash(plain_password: str) -> str:
    return password_hasher.hash(plain_password)


def verify_password(password_hash: str, plain_password: str) -> bool:
    return password_hasher.verify(password_hash, plain_password)
