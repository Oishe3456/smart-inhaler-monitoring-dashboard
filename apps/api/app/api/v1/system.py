"""Health of the API and its database."""

from fastapi import APIRouter, Request, Response

from app import __version__
from app.core.database import Database
from app.schemas.system import Health

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/health", responses={503: {"model": Health}})
async def health(request: Request, response: Response) -> Health:
    database: Database = request.app.state.database
    if await database.is_available():
        return Health(status="ok", database="ok", version=__version__)
    response.status_code = 503
    return Health(status="degraded", database="unavailable", version=__version__)
