from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings

URL = "postgresql+asyncpg://u:p@127.0.0.1:1/x"


def make(**values: object) -> Settings:
    return Settings(_env_file=None, database_url=URL, **values)  # type: ignore[arg-type]


def test_demo_mode_is_opt_in(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_ENV", raising=False)
    assert make().is_demo is False
    assert make(app_env="demo").is_demo is True


def test_unknown_provider_mode_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make(provider_risk="maybe")


def test_wildcard_cors_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make(cors_origins=["*"])


def test_database_password_is_not_shown_in_repr() -> None:
    assert "u:p@" not in repr(make())


def test_env_file_does_not_depend_on_the_working_directory() -> None:
    env_file = Settings.model_config["env_file"]
    assert isinstance(env_file, Path)
    assert env_file.is_absolute()
    assert env_file.parent.name == "api"
