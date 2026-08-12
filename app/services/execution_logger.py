import json
import logging
import logging.handlers
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ExecutionLogger:
    """
    Writes structured JSON log entries to a per-run-directory file.

    **Singleton-logger bug fix**
    Python's ``logging`` module keeps loggers in a global registry keyed by
    name.  The original code used the fixed name ``"multi_agent.execution"``
    for every instance, so the *first* instance registered a FileHandler for
    ``logs/agent_execution.log`` and all subsequent instances (even those
    pointing to a different directory) reused that same handler.

    The fix is to derive the logger name from the *absolute* log directory path,
    guaranteeing a unique logger — and therefore a unique FileHandler — for
    every distinct directory.  This is important for tests that monkeypatch CWD
    or pass a ``tmp_path``.
    """

    def __init__(
        self,
        log_directory: str = "logs",
    ):
        self.log_directory = Path(log_directory).resolve()

        self.log_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.log_file = self.log_directory / "agent_execution.log"

        # Use the absolute path as the logger name so every unique directory
        # gets its own logger instance (and its own FileHandler).
        logger_name = f"multi_agent.execution.{self.log_directory}"
        self.logger = logging.getLogger(logger_name)
        self.logger.setLevel(logging.INFO)

        # Propagation is disabled so entries only go to our file, not to the
        # root logger (which would send them to pytest's capture machinery and
        # potentially interfere with test output).
        self.logger.propagate = False

        if not self.logger.handlers:
            handler = logging.FileHandler(
                self.log_file,
                encoding="utf-8",
            )

            formatter = logging.Formatter("%(message)s")
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def log(
        self,
        run_id: str,
        agent: str,
        action: str,
        input_data: dict[str, Any] | None = None,
        output_data: dict[str, Any] | None = None,
        status: str | None = None,
        error: str | None = None,
    ) -> None:

        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "run_id": run_id,
            "agent": agent,
            "action": action,
            "status": status,
            "input": input_data or {},
            "output": output_data or {},
            "error": error,
        }

        self.logger.info(
            json.dumps(event, default=str)
        )