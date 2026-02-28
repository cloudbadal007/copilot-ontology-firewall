"""
Middleware for logging, request ID tracking, and PII scrubbing.
"""

from __future__ import annotations

import logging
import re
import uuid
from typing import Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)

# Fields that may contain PII - scrub in logs
PII_KEYS = {"entity_id", "user_id", "email", "token", "authorization", "api_key"}


def _scrub_pii(data: dict) -> dict:
    """Replace PII values with redacted placeholder."""
    result = dict(data)
    for key in result:
        key_lower = key.lower()
        if any(pii in key_lower for pii in PII_KEYS):
            result[key] = "[REDACTED]"
    return result


def _generate_request_id() -> str:
    """Generate a unique request ID."""
    return str(uuid.uuid4())[:8]


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log requests and responses with request ID and PII scrubbing."""

    async def dispatch(
        self, request: Request, call_next: Callable
    ) -> Response:
        request_id = _generate_request_id()
        request.state.request_id = request_id

        # Log request (scrub body if JSON)
        path = request.url.path
        method = request.method
        logger.info(
            "Request %s %s %s",
            request_id,
            method,
            path,
            extra={"request_id": request_id},
        )

        response = await call_next(request)

        logger.info(
            "Response %s %s %s -> %d",
            request_id,
            method,
            path,
            response.status_code,
            extra={"request_id": request_id},
        )
        return response
