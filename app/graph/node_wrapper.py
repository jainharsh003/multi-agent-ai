from pathlib import Path

from app.core.config import settings
from app.services.execution_logger import ExecutionLogger


def execute_node(
    agent_name: str,
    agent_function,
    state: dict,
) -> dict:
    """
    Wrap every graph node with structured logging.

    Uses ``settings.log_dir`` (resolved relative to the project root by the
    settings object) so that logs always land in the correct directory even
    when tests change the working directory.
    """

    log_dir = Path(settings.log_dir)
    # Resolve relative to the original project root (settings already handles
    # this for absolute paths; for relative paths we keep them as-is so that
    # the production server writes to `logs/` next to where it is launched).
    logger = ExecutionLogger(log_directory=str(log_dir))

    run_id = state.get("run_id", "UNKNOWN")

    input_data = {
        "current_agent": state.get("current_agent"),
        "intent": state.get("intent"),
        "source_type": state.get("source_type"),
        "file_path": state.get("file_path"),
    }

    logger.log(
        run_id=run_id,
        agent=agent_name,
        action="started",
        input_data=input_data,
        status="started",
    )

    try:
        result = agent_function(state)

        logger.log(
            run_id=run_id,
            agent=agent_name,
            action="completed",
            input_data=input_data,
            output_data={k: v for k, v in result.items() if not callable(v)},
            status=result.get("status"),
        )

        return result

    except Exception as exc:
        logger.log(
            run_id=run_id,
            agent=agent_name,
            action="failed",
            input_data=input_data,
            status="failed",
            error=str(exc),
        )
        raise