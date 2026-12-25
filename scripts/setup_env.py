"""Create the local .env files with a random database password. Existing files are kept."""

import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER = "change-me-local-only"


def read_setting(name: str) -> str:
    """Value from the root .env file."""
    text = (ROOT / ".env").read_text(encoding="utf-8")
    match = re.search(rf"^{name}=(.+)$", text, re.MULTILINE)
    if match is None:
        raise SystemExit(f"{name} is missing from .env. Compare it with .env.example.")
    return match.group(1).strip()


def create(target: Path, password: str) -> None:
    if target.exists():
        print(f"kept     {target.relative_to(ROOT)}")
        return
    template = target.with_name(".env.example").read_text(encoding="utf-8")
    target.write_text(template.replace(PLACEHOLDER, password), encoding="utf-8")
    print(f"created  {target.relative_to(ROOT)}")


def main() -> None:
    root_env = ROOT / ".env"
    password = read_setting("POSTGRES_PASSWORD") if root_env.exists() else secrets.token_hex(16)
    create(root_env, password)
    create(ROOT / "apps" / "api" / ".env", password)
    create(ROOT / "apps" / "web" / ".env", password)


if __name__ == "__main__":
    main()
