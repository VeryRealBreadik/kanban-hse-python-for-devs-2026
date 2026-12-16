from pydantic import BaseModel, Field, SecretStr


class AccountResponseSchema(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=100)
    surname: str = Field(min_length=1, max_length=200)
    username: str = Field(min_length=4, max_length=30)


class AccountCreateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    surname: str = Field(min_length=1, max_length=200)
    username: str = Field(min_length=4, max_length=30)
    plain_password: SecretStr = Field(min_length=8, max_length=100)


class AccountUpdatePasswordSchema(BaseModel):
    plain_password: SecretStr
