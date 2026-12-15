from typing import Literal

from pydantic import BaseModel


class AccountLoginSchema(BaseModel): ...


class TokenPairResponseSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"


class TokenRefreshSchema(BaseModel):
    refresh_token: str
