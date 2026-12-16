from typing import Literal

from pydantic import BaseModel, Field, SecretStr


class AccountLoginSchema(BaseModel):
    username: str = Field(min_length=4, max_length=30)
    plain_password: SecretStr = Field(min_length=8, max_length=100)


class TokenPairResponseSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"


class TokenRefreshSchema(BaseModel):
    refresh_token: str
