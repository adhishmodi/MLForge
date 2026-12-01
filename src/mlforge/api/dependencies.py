"""Shared HTTP dependencies."""

from mlforge.infrastructure.auth.jwt import get_current_owner

__all__ = ["get_current_owner"]
