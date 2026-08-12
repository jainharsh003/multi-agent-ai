import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.models.lineage import LineageEvent


class LineageService:

    def __init__(self, log_directory: str = "logs"):
        self.log_directory = Path(log_directory)

        self.log_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    def _get_log_file(self, run_id: str) -> Path:
        return self.log_directory / f"{run_id}.jsonl"

    def record_event(
        self,
        run_id: str,
        agent: str,
        action: str,
        status: str,
        input_data: dict[str, Any] | None = None,
        output_data: dict[str, Any] | None = None,
        error: str | None = None,
        duration_ms: float | None = None,
    ) -> LineageEvent:

        event = LineageEvent(
            run_id=run_id,
            timestamp=datetime.now(timezone.utc),
            agent=agent,
            action=action,
            status=status,
            input_data=input_data or {},
            output_data=output_data or {},
            error=error,
            duration_ms=duration_ms,
        )

        log_file = self._get_log_file(run_id)

        with log_file.open(
            "a",
            encoding="utf-8",
        ) as file:

            file.write(
                json.dumps(
                    event.model_dump(mode="json")
                )
                + "\n"
            )

        return event

    def get_run_events(
        self,
        run_id: str,
    ) -> list[dict[str, Any]]:

        log_file = self._get_log_file(run_id)

        if not log_file.exists():
            return []

        events = []

        with log_file.open(
            "r",
            encoding="utf-8",
        ) as file:

            for line in file:

                line = line.strip()

                if not line:
                    continue

                events.append(
                    json.loads(line)
                )

        return events

    def get_latest_run_id(self) -> str | None:

        log_files = list(
            self.log_directory.glob("*.jsonl")
        )

        if not log_files:
            return None

        latest_file = max(
            log_files,
            key=lambda file: file.stat().st_mtime,
        )

        return latest_file.stem