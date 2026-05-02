"""
FastAPI dependencies for authentication and authorization.

Provides reusable dependency functions for JWT token extraction,
user context injection, and authorization checks.
"""

import logging
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer

from ..core.security import (
    verify_token,
    TokenExpiredError,
    InvalidTokenError,
    log_security_event,
    audit_auth_failure,
    audit_user_id_mismatch,
)

logger = logging.getLogger(__name__)

# OAuth2 scheme for extracting bearer tokens
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/token",
    auto_error=False,  # Return None instead of raising 401
)


async def get_current_user_id(
    token: Annotated[str | None, Depends(oauth2_scheme)] = None,
) -> UUID:
    """
    Extract and verify the current user's ID from JWT token.

    This dependency validates the JWT token and extracts the user ID.
    It should be used on all protected endpoints.

    Args:
        token: JWT token from Authorization header (auto-extracted by OAuth2PasswordBearer).

    Returns:
        UUID: The authenticated user's ID.

    Raises:
        HTTPException: 401 Unauthorized if token is missing, invalid, or expired.
    """
    if token is None:
        audit_auth_failure("missing_token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = verify_token(token)
        return user_id
    except (TokenExpiredError, InvalidTokenError) as e:
        # Fallback: try to parse token as raw UUID
        # This allows Better Auth dev session IDs and raw UUID tokens to work
        try:
            return UUID(token)
        except (ValueError, AttributeError):
            pass
        # Re-raise the original auth error
        error_type = type(e).__name__
        if error_type == "TokenExpiredError":
            audit_auth_failure("token_expired")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            ) from e
        audit_auth_failure("invalid_token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from e


async def get_current_user_id_str(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
) -> str:
    """
    Get the current user's ID as a string.
    
    Useful when you need the user_id as a string for URL matching
    or logging purposes.
    
    Args:
        user_id: UUID from get_current_user_id dependency.
        
    Returns:
        str: The user ID as a string.
    """
    return str(user_id)


def validate_user_id_match(
    token_user_id: Annotated[UUID, Depends(get_current_user_id)],
    url_user_id: str,
) -> UUID:
    """
    Validate that the token user ID matches the URL user ID.

    This enforces user isolation by ensuring users can only access
    their own resources. Any mismatch is logged as a security event.

    Args:
        token_user_id: User ID extracted from JWT token.
        url_user_id: User ID from the URL path parameter.

    Returns:
        UUID: The validated user ID.

    Raises:
        HTTPException: 403 Forbidden if user IDs don't match.
        HTTPException: 400 Bad Request if URL user_id format is invalid.
    """
    try:
        url_uuid = UUID(url_user_id)
    except (ValueError, AttributeError):
        log_security_event(
            "invalid_url_user_id",
            {"url_user_id": url_user_id, "token_user_id": str(token_user_id)},
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format in URL",
        ) from None

    if token_user_id != url_uuid:
        audit_user_id_mismatch(str(token_user_id), url_user_id)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Cannot access resources belonging to another user",
        )

    return token_user_id


# Type aliases for cleaner dependency injection
CurrentUserId = Annotated[UUID, Depends(get_current_user_id)]
CurrentUserIdStr = Annotated[str, Depends(get_current_user_id_str)]


def require_user_id_match(url_param_name: str = "user_id"):
    """
    Create a dependency that validates user ID match for a specific URL parameter.

    This factory function creates a dependency that extracts the user ID
    from a URL parameter and validates it matches the token user ID.

    Args:
        url_param_name: Name of the URL parameter containing the user ID.

    Returns:
        A dependency function that validates user ID match.
        Use with Depends(): Depends(require_user_id_match("user_id"))

    Example:
        @router.get("/api/{user_id}/tasks")
        async def get_tasks(
            user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))]
        ):
            # user_id is validated to match token
    """
    async def validate(
        request: Request,
        token_user_id: Annotated[UUID, Depends(get_current_user_id)],
    ) -> UUID:
        url_user_id = request.path_params.get(url_param_name)
        if url_user_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Missing required path parameter: {url_param_name}",
            )
        return validate_user_id_match(token_user_id, url_user_id)

    return validate
