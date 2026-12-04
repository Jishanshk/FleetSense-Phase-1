
"""FleetSense - Deployment Dashboard Entry Point."""

from pathlib import Path

deployment_app = Path(__file__).with_name("app_deploy.py")

exec(
    compile(
        deployment_app.read_text(encoding="utf-8"),
        str(deployment_app),
        "exec",
    )
)
