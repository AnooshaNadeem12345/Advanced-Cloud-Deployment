"""
JWT Security utilities for token verification and user extraction.

Provides stateless JWT verification using the Better Auth shared secret.
All tokens are verified without external service calls.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

import jwt
from jwt.exceptions import (
    ExpiredSignatureError,
    InvalidTokenError,
    DecodeError,
    InvalidSignatureError,
    InvalidAlgorithmError,
)

from .config import get_settings

logger = logging.getLogger(__name__)


class SecurityError(Exception):
    """Base exception for security-related errors."""

    pass


class TokenExpiredError(SecurityError):
    """Raised when a JWT token has expired."""

    pass


class InvalidTokenError(SecurityError):
    """Raised when a JWT token is invalid."""

    pass


def decode_token(token: str) -> dict[str, Any]:
    """
    Decode and verify a JWT token.

    Verifies the token signature using the Better Auth secret and
    validates standard claims (exp, iat, nbf).

    Args:
        token: The JWT token string to decode.

    Returns:
        dict: The decoded token payload.

    Raises:
        TokenExpiredError: If the token has expired.
        InvalidTokenError: If the token is invalid or cannot be decoded.
    """
    settings = get_settings()

    try:
        payload = jwt.decode(
            token,
            settings.better_auth_secret,
            algorithms=[settings.jwt_algorithm],
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_iat": True,
                "require": ["exp"],
            },
        )
        return payload
    except ExpiredSignatureError as e:
        log_security_event("token_expired", {"reason": "Token signature expired", "error": str(e)})
        logger.warning("Token expired: %s", str(e))
        raise TokenExpiredError("Token has expired") from e
    except InvalidSignatureError as e:
        log_security_event(
            "invalid_signature",
            {"reason": "Token signature verification failed", "error": str(e)},
        )
        logger.warning("Invalid token signature: %s", str(e))
        raise InvalidTokenError("Invalid token signature") from e
    except InvalidAlgorithmError as e:
        log_security_event(
            "invalid_algorithm",
            {"reason": "Invalid JWT algorithm used", "error": str(e)},
        )
        logger.warning("Invalid token algorithm: %s", str(e))
        raise InvalidTokenError("Invalid token algorithm") from e
    except (DecodeError, InvalidTokenError) as e:
        log_security_event(
            "decode_error",
            {"reason": "Token decoding failed", "error": str(e)},
        )
        logger.warning("Invalid token: %s", str(e))
        raise InvalidTokenError("Invalid token") from e


def validate_token_expiry(payload: dict[str, Any]) -> bool:
    """
    Validate that a token has not expired.
    
    This is a secondary check in case the token was decoded with
    expiry verification disabled.
    
    Args:
        payload: The decoded token payload.
        
    Returns:
        bool: True if token is still valid, False if expired.
        
    Raises:
        TokenExpiredError: If the token has expired.
    """
    exp_timestamp = payload.get("exp")
    if exp_timestamp is None:
        raise InvalidTokenError("Token missing 'exp' claim")
    
    exp_datetime = datetime.fromtimestamp(exp_timestamp, tz=timezone.utc)
    now = datetime.now(timezone.utc)
    
    if now >= exp_datetime:
        raise TokenExpiredError("Token has expired")
    
    return True


def extract_user_id(payload: dict[str, Any]) -> UUID:
    """
    Extract the user ID from a decoded token payload.
    
    Looks for user_id in standard claim locations:
    - 'sub' (subject claim)
    - 'user_id' (custom claim)
    
    Args:
        payload: The decoded token payload.
        
    Returns:
        UUID: The user ID extracted from the token.
        
    Raises:
        InvalidTokenError: If user_id cannot be extracted or is invalid.
    """
    user_id = payload.get("user_id") or payload.get("sub")
    
    if user_id is None:
        raise InvalidTokenError("Token missing user_id claim")
    
    try:
        if isinstance(user_id, UUID):
            return user_id
        return UUID(str(user_id))
    except (ValueError, AttributeError) as e:
        raise InvalidTokenError(f"Invalid user_id format: {user_id}") from e


def verify_token(token: str) -> UUID:
    """
    Verify a JWT token and extract the user ID.
    
    This is the main entry point for token verification. It performs
    all validation steps and returns the authenticated user ID.
    
    Args:
        token: The JWT token string to verify.
        
    Returns:
        UUID: The authenticated user's ID.
        
    Raises:
        TokenExpiredError: If the token has expired.
        InvalidTokenError: If the token is invalid.
    """
    payload = decode_token(token)
    validate_token_expiry(payload)
    return extract_user_id(payload)


def log_security_event(event_type: str, details: dict[str, Any]) -> None:
    """
    Log a security-related event for audit purposes.

    Logs security events without exposing sensitive data.
    Used for tracking failed authentication attempts, user_id mismatches,
    token validation failures, and other security-relevant activities.

    Security events are logged at WARNING level to ensure visibility
    while maintaining audit trail.

    Args:
        event_type: Type of security event. Supported types:
            - 'auth_failure': Failed authentication attempt
            - 'user_id_mismatch': User tried to access another user's resource
            - 'token_expired': Token has expired
            - 'invalid_signature': Token signature verification failed
            - 'invalid_token': Token is malformed or invalid
            - 'decode_error': Token decoding failed
            - 'invalid_algorithm': Invalid JWT algorithm used
            - 'invalid_url_user_id': URL contains malformed user_id
        details: Event details (sensitive data will be redacted).
            Should include context like token_user_id, url_user_id, reason, etc.
    """
    # Redact sensitive information before logging
    sensitive_keys = ("token", "password", "secret", "authorization", "credentials")
    safe_details = {
        k: v for k, v in details.items()
        if k.lower() not in sensitive_keys
    }

    # Add timestamp for audit trail
    safe_details["timestamp"] = datetime.now(timezone.utc).isoformat()

    # Log security events at WARNING level for visibility
    # This ensures they appear in production logs and can be monitored
    logger.warning(
        "SECURITY_AUDIT: event_type=%s, details=%s",
        event_type,
        safe_details,
    )


def audit_auth_failure(reason: str, user_agent: Optional[str] = None) -> None:
    """
    Log an authentication failure for audit purposes.

    Args:
        reason: Reason for the authentication failure.
        user_agent: Optional user agent string from the request.
    """
    details = {"reason": reason}
    if user_agent:
        details["user_agent"] = user_agent[:100]  # Truncate to prevent log flooding
    log_security_event("auth_failure", details)


def audit_user_id_mismatch(token_user_id: str, url_user_id: str) -> None:
    """
    Log a user ID mismatch attempt for audit purposes.

    This is a critical security event indicating a user attempted to
    access resources belonging to another user.

    Args:
        token_user_id: User ID from the JWT token.
        url_user_id: User ID from the URL path parameter.
    """
    log_security_event(
        "user_id_mismatch",
        {
            "token_user_id": token_user_id,
            "url_user_id": url_user_id,
            "severity": "HIGH",
        },
    )
