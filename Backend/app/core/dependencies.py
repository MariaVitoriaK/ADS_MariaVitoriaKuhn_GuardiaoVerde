"""Reexporta as dependências de segurança para facilitar os imports das rotas."""

from app.core.security import (
    authenticate_user,
    get_current_active_user,
    get_current_admin_user,
    get_current_primary_admin_user,
    oauth2_scheme,
)

__all__ = [
    "authenticate_user",
    "get_current_active_user",
    "get_current_admin_user",
    "get_current_primary_admin_user",
    "oauth2_scheme",
]