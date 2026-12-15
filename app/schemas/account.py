from pydantic import BaseModel


class AccountResponseSchema(BaseModel): ...


class AccountCreateSchema(BaseModel): ...


class AccountUpdatePasswordSchema(BaseModel): ...
