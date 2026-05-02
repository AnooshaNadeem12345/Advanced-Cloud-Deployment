"""
API module for routes and dependencies.

This module contains:
- routes: FastAPI route handlers (endpoints)
- deps: Reusable dependencies for authentication and authorization
"""

from .deps import (
    get_current_user_id,
    get_current_user_id_str,
    validate_user_id_match,
    require_user_id_match,
    CurrentUserId,
    CurrentUserIdStr,
)

__all__ = [
    "get_current_user_id",
    "get_current_user_id_str",
    "validate_user_id_match",
    "require_user_id_match",
    "CurrentUserId",
    "CurrentUserIdStr",
]
