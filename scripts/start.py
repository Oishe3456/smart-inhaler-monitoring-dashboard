"""Start database, API and web app in Docker and wait until they work. Needs Python and Docker."""

import os
import shutil
import subprocess

import setup_env


def host_port(name: str) -> str:
    """Docker Compose prefers a variable of the shell over .env."""
    return os.environ.get(name) or setup_env.read_setting(name)


def main() -> None:
    if shutil.which("docker") is None:
        raise SystemExit("Docker was not found. Install Docker Desktop and start it.")
    setup_env.main()
    command = ["docker", "compose", "up", "--build", "--wait"]
    if subprocess.run(command, cwd=setup_env.ROOT).returncode != 0:
        raise SystemExit("The start failed. Run `docker compose logs` to see the reason.")
    print()
    print(f"Dashboard  http://localhost:{host_port('WEB_HOST_PORT')}")
    print(f"API docs   http://localhost:{host_port('API_HOST_PORT')}/docs")
    print("Stop with  docker compose down")


if __name__ == "__main__":
    main()
