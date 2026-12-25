"""Demo controls. This router is registered only when APP_ENV=demo."""

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.api.dependencies import Scenarios
from app.demo.scenarios import SCENARIOS
from app.schemas.read import ScenarioActivated, ScenarioOut

router = APIRouter(tags=["demo"])

PLACEHOLDER = Path(__file__).resolve().parents[2] / "demo" / "assets" / "frame-placeholder.svg"


@router.get("/demo/scenarios")
async def list_scenarios() -> list[ScenarioOut]:
    return [
        ScenarioOut(key=item.key, title=item.title, description=item.description)
        for item in SCENARIOS.values()
    ]


@router.post("/demo/scenarios/{key}/activate", status_code=201)
async def activate_scenario(service: Scenarios, key: str) -> ScenarioActivated:
    session_id = await service.activate(key)
    return ScenarioActivated(session_id=session_id, patient_id=SCENARIOS[key].patient_code)


@router.get(
    "/technique/frames/demo-placeholder",
    response_class=FileResponse,
    responses={200: {"content": {"image/svg+xml": {}}}},
)
async def get_demo_frame() -> FileResponse:
    return FileResponse(PLACEHOLDER, media_type="image/svg+xml")
