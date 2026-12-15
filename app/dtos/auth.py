from pydantic import BaseModel


class TokensPairDTO(BaseModel):
    access_token: str
    refresh_token: str
