from typing import Any

from app.core.config import settings
from app.core.constants import AgentName
from app.graph.state import AgentState
from app.services.lineage_service import LineageService


def lineage_agent(state: AgentState) -> dict:
    """
    Agent 6 — Documentation & Lineage Agent.

    Records agent actions and retrieves historical run information.
    Uses ``settings.log_dir`` so logs are always written to the correct
    directory regardless of working directory.
    """

    run_id = state.get("run_id")

    if not run_id:
        return {
            "current_agent": AgentName.LINEAGE,
            "status": "failed",
            "errors": ["run_id is required"],
        }

    lineage_service = LineageService(log_directory=settings.log_dir)

    action = state.get("lineage_action", "record")

    # --------------------------------------------------
    # Record current agent action
    # --------------------------------------------------

    if action == "record":

        agent = state.get("lineage_agent_name", "unknown")
        event_action = state.get("lineage_event_action", "unknown")
        status = state.get("status", "unknown")

        event = lineage_service.record_event(
            run_id=run_id,
            agent=agent,
            action=event_action,
            status=status,
            input_data=state.get("lineage_input", {}),
            output_data=state.get("lineage_output", {}),
            error=state.get("lineage_error"),
        )

        return {
            "current_agent": AgentName.LINEAGE,
            "lineage_events": [event.model_dump(mode="json")],
        }

    # --------------------------------------------------
    # Retrieve latest run
    # --------------------------------------------------

    if action == "latest_run":

        latest_run_id = lineage_service.get_latest_run_id()

        if not latest_run_id:
            return {
                "current_agent": AgentName.LINEAGE,
                "status": "success",
                "lineage_summary": "No previous runs were found.",
            }

        events = lineage_service.get_run_events(latest_run_id)

        summary = build_run_summary(latest_run_id, events)

        return {
            "current_agent": AgentName.LINEAGE,
            "status": "success",
            "lineage_summary": summary,
            "lineage_events": events,
        }

    return {
        "current_agent": AgentName.LINEAGE,
        "status": "failed",
        "errors": [f"Unknown lineage action: {action}"],
    }


def build_run_summary(
    run_id: str,
    events: list[dict[str, Any]],
) -> str:

    if not events:
        return f"Run {run_id} has no recorded events."

    lines = [
        f"Run {run_id} summary:",
        "",
    ]

    for event in events:
        lines.append(
            (
                f"- {event['agent']} "
                f"performed '{event['action']}' "
                f"with status "
                f"'{event['status']}'."
            )
        )

        if event.get("error"):
            lines.append(f"  Error: {event['error']}")

    return "\n".join(lines)