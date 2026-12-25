"""All version 1 routes."""

from fastapi import APIRouter

from app.api.dependencies import ERRORS
from app.api.v1 import demo, events, modules, sessions, system


def build_router(*, include_demo: bool) -> APIRouter:
    router = APIRouter(prefix="/api/v1")
    router.include_router(system.router)
    for module in (sessions, modules, events):
        router.include_router(module.router, responses=ERRORS)
    if include_demo:
        router.include_router(demo.router, responses=ERRORS)
    return router
