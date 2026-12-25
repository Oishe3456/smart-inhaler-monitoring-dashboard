"""Log output of the application. Each entry names the request it belongs to.

IDs, codes and field names only: submitted and stored values can be health details.
"""

import logging
from contextvars import ContextVar

current_request_id: ContextVar[str | None] = ContextVar("current_request_id", default=None)

FORMAT = "%(asctime)s %(levelname)s %(name)s [%(request_id)s] %(message)s"


def _add_request_id(record: logging.LogRecord) -> bool:
    record.request_id = current_request_id.get() or "-"
    return True


def configure_logging() -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(FORMAT))
    handler.addFilter(_add_request_id)
    logger = logging.getLogger("app")
    logger.handlers = [handler]
    logger.setLevel(logging.INFO)
