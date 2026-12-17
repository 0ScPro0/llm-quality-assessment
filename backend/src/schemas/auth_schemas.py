from pydantic import BaseModel


class AccessToken(BaseModel):
    access_token: str
    access_token_expires_in: int


class RefreshToken(BaseModel):
    refresh_token: str
    refresh_token_expires_in: int


class Token(AccessToken, RefreshToken):
    pass
