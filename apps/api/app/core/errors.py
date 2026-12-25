"""Application errors and their mapping to the documented error envelope."""

import logging
import socket
from typing import Any
from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DBAPIError, InterfaceError, OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import current_request_id

logger = logging.getLogger("app.errors")

Details = list[dict[str, str]]


class AppError(Exception):
    status = 500
    code = "INTERNAL_ERROR"

    def __init__(self, message: str, *, details: Details | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or []


class NotFoundError(AppError):
    status = 404

    def __init__(self, entity: str, identifier: str) -> None:
        super().__init__(f"{entity} {identifier} does not exist.")
        self.code = f"{entity.upper().replace(' ', '_')}_NOT_FOUND"


class ConflictError(AppError):
    status = 409
    code = "CONFLICT"


class ForbiddenError(AppError):
    status = 403
    code = "FORBIDDEN"


class InvalidInputError(AppError):
    status = 422
    code = "VALIDATION_ERROR"


def error_response(
    request: Request, status: int, code: str, message: str, details: Details | None = None
) -> JSONResponse:
    """Answer with the error envelope and leave a line in the log that can be matched with it."""
    level = logging.ERROR if status >= 500 else logging.INFO
    # Quoted, because the path comes from outside and could contain a line break.
    logger.log(level, "%s %s %s %s", request.method, quote(request.url.path), status, code)
    body: dict[str, Any] = {
        "error": {
            "code": code,
            "message": message,
            "details": details or [],
            "request_id": current_request_id.get(),
        }
    }
    return JSONResponse(body, status_code=status)


async def _app_error(request: Request, exc: AppError) -> JSONResponse:
    return error_response(request, exc.status, exc.code, exc.message, exc.details)


async def _validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    # The submitted value is left out on purpose: it may contain health details.
    details = [
        {"field": ".".join(str(part) for part in item["loc"]), "message": item["msg"]}
        for item in exc.errors()
    ]
    logger.info("invalid: %s", [item["field"] for item in details])
    return error_response(request, 422, "VALIDATION_ERROR", "The request is not valid.", details)


async def _http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    code = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}.get(exc.status_code, "HTTP_ERROR")
    return error_response(request, exc.status_code, code, str(exc.detail))


async def _unavailable(request: Request, exc: Exception) -> JSONResponse:
    logger.error("database unavailable: %s", type(exc).__name__)
    return error_response(
        request, 503, "SERVICE_UNAVAILABLE", "The database is not available. Try again shortly."
    )


async def _os_error(request: Request, exc: OSError) -> JSONResponse:
    # asyncio reports some connection faults as a plain OSError. Other subclasses, such as a
    # missing file, have nothing to do with the database.
    if type(exc) is OSError:
        return await _unavailable(request, exc)
    raise exc


async def _database_error(request: Request, exc: DBAPIError) -> JSONResponse:
    if exc.connection_invalidated:
        return await _unavailable(request, exc)
    cause = getattr(exc.orig, "__cause__", None) or exc
    logger.error(
        "statement failed: %s, constraint %s",
        type(cause).__name__,
        getattr(cause, "constraint_name", None),
    )
    raise exc


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _app_error)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, _validation_error)  # type: ignore[arg-type]
    app.add_exception_handler(StarletteHTTPException, _http_error)  # type: ignore[arg-type]
    app.add_exception_handler(DBAPIError, _database_error)  # type: ignore[arg-type]
    app.add_exception_handler(OSError, _os_error)  # type: ignore[arg-type]
    for unavailable in (
        OperationalError,
        InterfaceError,
        PoolTimeoutError,
        ConnectionError,
        TimeoutError,
        socket.gaierror,
    ):
        app.add_exception_handler(unavailable, _unavailable)
