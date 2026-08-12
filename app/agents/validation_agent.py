import shutil
from pathlib import Path
import pandas as pd

from app.core.config import settings
from app.core.constants import AgentName
from app.graph.state import AgentState
from app.models.validation import ValidationReport
from app.services.validation_service import ValidationService


def _get_clean_filename(file_path: str) -> str:
    """Strip prefixed foldernames/prefixes to keep a clean base filename."""
    name = Path(file_path).name
    for prefix in ("healed_", "processed_", "failed_"):
        if name.startswith(prefix):
            name = name[len(prefix):]
    return name


def validation_agent(state: AgentState) -> dict:
    """
    Agent 4 — Validation & Anomaly Agent.

    Validates input CSV data against schema and automatically saves:
    - Validated data -> data/processed/processed_<filename>.csv (status success/warning)
    - Failed data -> data/failed/failed_<filename>.csv (status critical/failed)
    """

    file_path = state.get("file_path")
    schema = state.get("schema")

    if not file_path:
        return {
            "current_agent": AgentName.VALIDATION,
            "status": "failed",
            "errors": ["file_path is required"],
        }

    if not schema:
        return {
            "current_agent": AgentName.VALIDATION,
            "status": "failed",
            "errors": ["schema is required"],
        }

    clean_name = _get_clean_filename(file_path)

    try:
        data = pd.read_csv(
            file_path,
            delimiter=schema.get("delimiter", ","),
        )

        validation_service = ValidationService()

        report: ValidationReport = validation_service.validate(
            data=data,
            schema=schema,
        )

        result: dict = {
            "current_agent": AgentName.VALIDATION,
            "validation_report": report.model_dump(),
            "errors": [issue.model_dump() for issue in report.errors],
            "warnings": [issue.model_dump() for issue in report.warnings],
            "status": report.status,
        }

        # ------------------------------------------------------
        # Directory Lifecycle Routing
        # ------------------------------------------------------
        if report.status in ("success", "warning"):
            processed_dir = Path(settings.data_processed_dir)
            processed_dir.mkdir(parents=True, exist_ok=True)
            processed_file = processed_dir / f"processed_{clean_name}"
            data.to_csv(processed_file, index=False)
            result["processed_file_path"] = str(processed_file).replace("\\", "/")

        elif report.status in ("critical", "failed"):
            failed_dir = Path(settings.data_failed_dir)
            failed_dir.mkdir(parents=True, exist_ok=True)
            failed_file = failed_dir / f"failed_{clean_name}"
            data.to_csv(failed_file, index=False)
            result["failed_file_path"] = str(failed_file).replace("\\", "/")

        return result

    except FileNotFoundError:
        failed_dir = Path(settings.data_failed_dir)
        failed_dir.mkdir(parents=True, exist_ok=True)
        return {
            "current_agent": AgentName.VALIDATION,
            "status": "failed",
            "errors": [f"Input file not found: {file_path}"],
        }

    except Exception as exc:
        failed_dir = Path(settings.data_failed_dir)
        failed_dir.mkdir(parents=True, exist_ok=True)
        failed_file = failed_dir / f"failed_{clean_name}"
        if Path(file_path).exists():
            shutil.copy(file_path, failed_file)
            
        return {
            "current_agent": AgentName.VALIDATION,
            "status": "failed",
            "errors": [f"Validation failed: {str(exc)}"],
            "failed_file_path": str(failed_file).replace("\\", "/") if Path(file_path).exists() else None,
        }