"""Schema de resposta emitido após uma autenticação bem-sucedida."""

from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str
