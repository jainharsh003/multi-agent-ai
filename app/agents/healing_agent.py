import time
from pathlib import Path

import pandas as pd

from app.core.config import settings
from app.core.constants import (
    AgentName,
    HealingStatus,
    WorkflowStatus,
)
from app.graph.state import AgentState
from app.services.healing_service import HealingService


def healing_agent(state: AgentState) -> dict:
    """
    Agent 5 — Self-Healing Agent.

    Attempts to automatically repair known pipeline errors:
    1. Retries missing or empty input files (up to max_retries).
    2. Auto-detects and corrects wrong CSV delimiters (e.g. ';' or '\\t' -> ',').
    3. Auto-fills missing optional/default schema fields and null values.
    4. Saves healed files and updates file_path in state for Agent 4 re-validation.
    """

    file_path = state.get("file_path")
    schema = state.get("schema")

    healing_attempts = state.get("healing_attempts", 0)
    healing_actions = list(state.get("healing_actions", []))

    if not file_path:
        return {
            "current_agent": AgentName.HEALING,
            "status": WorkflowStatus.FAILED,
            "healing_status": HealingStatus.FAILED,
            "errors": ["file_path is required"],
        }

    if not schema:
        return {
            "current_agent": AgentName.HEALING,
            "status": WorkflowStatus.FAILED,
            "healing_status": HealingStatus.FAILED,
            "errors": ["schema is required"],
        }

    healing_service = HealingService(
        max_retries=settings.max_healing_retries
    )

    p_path = Path(file_path)

    # ------------------------------------------------------
    # Scenario 1: Missing or Empty input file
    # ------------------------------------------------------
    file_missing = not p_path.exists()
    file_empty = p_path.exists() and p_path.stat().st_size == 0

    if file_missing or file_empty:
        current_attempt = healing_attempts + 1
        reason = "missing" if file_missing else "empty"

        if current_attempt <= settings.max_healing_retries:
            action = (
                f"File '{file_path}' is {reason}. "
                f"Retry attempt {current_attempt} of {settings.max_healing_retries}."
            )
            time.sleep(0.1)  # Brief pause before retry attempt

            return {
                "current_agent": AgentName.HEALING,
                "status": WorkflowStatus.HEALING,
                "healing_status": HealingStatus.RETRY,
                "healing_attempts": current_attempt,
                "healing_actions": healing_actions + [action],
            }

        # Maximum retries reached -> escalate
        action = (
            f"File '{file_path}' could not be processed ({reason}) "
            f"after {current_attempt} attempt(s)."
        )

        return {
            "current_agent": AgentName.HEALING,
            "status": WorkflowStatus.ESCALATED,
            "healing_status": HealingStatus.ESCALATED,
            "healing_attempts": current_attempt,
            "healing_actions": healing_actions + [action],
            "errors": [action],
        }

    # ------------------------------------------------------
    # Scenario 2: File exists — attempt known repairs
    # ------------------------------------------------------
    new_actions: list[str] = []

    try:
        # Step A: Check & fix wrong CSV delimiter
        data, _delim, delim_action = healing_service.detect_and_fix_delimiter(
            file_path=file_path,
            schema=schema,
        )
        if delim_action:
            new_actions.append(delim_action)

        if data is None:
            # Fallback read if delimiter detection didn't override
            data = pd.read_csv(
                file_path,
                delimiter=schema.get("delimiter", ","),
            )

        # Step B: Auto-fill missing schema fields and null values
        healed_data, heal_actions = healing_service.heal_schema_and_missing_values(
            data=data,
            schema=schema,
        )
        if heal_actions:
            new_actions.extend(heal_actions)

        # --------------------------------------------------
        # If automatic repairs were made: save healed file & re-validate
        # --------------------------------------------------
        if new_actions:
            healed_file_path = healing_service.save_healed_file(
                data=healed_data,
                original_file_path=file_path,
                healed_dir=settings.data_healed_dir,
            )

            all_actions = healing_actions + new_actions

            return {
                "current_agent": AgentName.HEALING,
                "status": WorkflowStatus.HEALING,
                "healing_status": HealingStatus.REPAIRED,
                "healing_attempts": healing_attempts + 1,
                "healing_actions": all_actions,
                "file_path": healed_file_path,  # Updates file_path so Agent 4 re-validates healed CSV!
                "processed_data": healed_data,
            }

        # --------------------------------------------------
        # If no repairs could fix remaining critical issues -> escalate
        # --------------------------------------------------
        action = f"Self-healing evaluated file '{file_path}' but remaining validation issues require escalation."
        return {
            "current_agent": AgentName.HEALING,
            "status": WorkflowStatus.ESCALATED,
            "healing_status": HealingStatus.ESCALATED,
            "healing_attempts": healing_attempts + 1,
            "healing_actions": healing_actions + [action],
            "errors": state.get("errors") or [action],
        }

    except Exception as exc:
        action = f"Self-healing failed: {str(exc)}"
        return {
            "current_agent": AgentName.HEALING,
            "status": WorkflowStatus.FAILED,
            "healing_status": HealingStatus.FAILED,
            "healing_attempts": healing_attempts + 1,
            "healing_actions": healing_actions + [action],
            "errors": [action],
        }