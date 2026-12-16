from pydantic import BaseModel, Field


class AccountCreateDTO(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    surname: str = Field(min_length=1, max_length=200)
    username: str = Field(min_length=4, max_length=30)
    password_hash: str


class AccountUpdatePasswordDTO(BaseModel):
    password_hash: str
