"""Request identifier and last-resort fault handling.

This sits inside the CORS middleware, so even a 500 response can be read by the dashboard.
"""

import logging
import traceback
from collections.abc import Awaitable, Callable
from uuid import uuid4

from fastapi import Request, Response

from app.core.errors import error_response
from app.core.logging import current_request_id

logger = logging.getLogger("app.requests")


async def request_context(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    request_id = f"req-{uuid4().hex[:12]}"
    current_request_id.set(request_id)
    try:
        response = await call_next(request)
    except Exception as exc:
        # The message is left out: it can repeat submitted or stored values.
        place = "".join(traceback.format_tb(exc.__traceback__))
        logger.error("unhandled %s\n%s", type(exc).__name__, place)
        response = error_response(
            request, 500, "INTERNAL_ERROR", "Something went wrong on the server."
        )
    response.headers["X-Request-ID"] = request_id
    return response
