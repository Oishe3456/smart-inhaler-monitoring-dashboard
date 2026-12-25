"""Write the API contract to `contracts/`: `python -m app.export_contracts [--check]`.

`openapi.json` describes the running API. `ingest/*.schema.json` describes what each source will
send, so that integrators can prepare before the ingest endpoints exist (M9).
"""

import argparse
import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from app.core.config import Settings
from app.main import create_app
from app.schemas.ingest import (
    AirflowReadingIn,
    EnvironmentReadingIn,
    RiskPredictionIn,
    TechniqueResultIn,
)

CONTRACTS_DIR = Path(__file__).resolve().parents[3] / "contracts"

INGEST_SCHEMAS: dict[str, type[BaseModel]] = {
    "environment-reading": EnvironmentReadingIn,
    "risk-prediction": RiskPredictionIn,
    "airflow-reading": AirflowReadingIn,
    "technique-result": TechniqueResultIn,
}


def build_documents() -> dict[str, dict[str, Any]]:
    # The address is never contacted. Demo mode includes the demo endpoints in the contract.
    settings = Settings(
        _env_file=None, app_env="demo", database_url="postgresql+asyncpg://unused/unused"
    )
    documents = {"openapi.json": create_app(settings).openapi()}
    for name, schema in INGEST_SCHEMAS.items():
        documents[f"ingest/{name}.schema.json"] = schema.model_json_schema()
    return documents


def outdated_files(directory: Path, *, write: bool) -> list[str]:
    outdated = []
    for name, document in build_documents().items():
        path = directory / name
        text = json.dumps(document, indent=2, ensure_ascii=False) + "\n"
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            outdated.append(name)
            if write:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8", newline="\n")
    return outdated


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if a file is out of date")
    check = parser.parse_args().check
    changed = outdated_files(CONTRACTS_DIR, write=not check)
    print("\n".join(changed) or "Contracts are up to date.")
    raise SystemExit(1 if check and changed else 0)
