from typing import Any, TypedDict


class AgentState(TypedDict, total=False):


    # ---------------------------------------------------------
    # Conversation
    # ---------------------------------------------------------
    user_message: str
    intent: str
    structured_request: dict[str, Any]
    final_response: str

    # ---------------------------------------------------------
    # Run information
    # ---------------------------------------------------------
    run_id: str
    source_type: str
    file_path: str

    # ---------------------------------------------------------
    # Workflow
    # ---------------------------------------------------------
    current_agent: str
    next_agent: str
    status: str
    errors: list[Any]
    warnings: list[Any]

    # ---------------------------------------------------------
    # Configuration
    # ---------------------------------------------------------
    schema: dict[str, Any]

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------
    validation_report: dict[str, Any]

    # ---------------------------------------------------------
    # Self-healing
    # ---------------------------------------------------------
    healing_attempts: int
    healing_actions: list[str]
    healing_status: str

    # ---------------------------------------------------------
    # Processed data
    # ---------------------------------------------------------
    processed_data: Any

    # ---------------------------------------------------------
    # Lineage
    # ---------------------------------------------------------
    lineage_action: str
    lineage_agent_name: str
    lineage_event_action: str
    lineage_input: dict[str, Any]
    lineage_output: dict[str, Any]
    lineage_error: str
    lineage_events: list[dict[str, Any]]
    lineage_summary: str

    # ---------------------------------------------------------
    # Execution
    # ---------------------------------------------------------
    execution_events: list[dict[str, Any]]