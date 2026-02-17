"""Application entrypoint — builds the Magentic workflow and launches DevUI."""

import logging
import sys
from pathlib import Path

# Ensure the project root is on sys.path so `src.*` imports work
# regardless of how the script is invoked (python src/main.py, python -m src.main, etc.)
_PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from src.config import get_devui_host, get_devui_port
from src.observability import configure_observability
from src.workflow.magentic import build_magentic_workflow

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    """Wire everything together and launch DevUI."""
    from agent_framework.devui import serve

    # 1. Configure observability (must be first — before any agent/workflow creation)
    configure_observability()

    # 2. Build the Magentic workflow
    logger.info("Building Magentic workflow...")
    workflow = build_magentic_workflow()
    logger.info("Workflow built successfully")

    # 3. Launch DevUI — register the Workflow directly for graph visualization + chat
    host = get_devui_host()
    port = get_devui_port()
    logger.info("Starting DevUI on %s:%d", host, port)

    serve(
        entities=[workflow],
        host=host,
        port=port,
        auto_open=False,
        instrumentation_enabled=True,
    )


if __name__ == "__main__":
    main()
