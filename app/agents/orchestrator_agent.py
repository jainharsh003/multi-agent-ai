from app.core.constants import AgentName, ConversationIntent, WorkflowRoute
from app.graph.state import AgentState
from app.services.orchestration_service import (
    OrchestrationService,
)


def orchestrator_agent(
    state: AgentState,
) -> dict:

    orchestration_service = OrchestrationService()

    next_agent = orchestration_service.determine_next_step(state)

    result: dict = {
        "current_agent": AgentName.ORCHESTRATOR,
        "next_agent": next_agent,
    }

    # When routing to lineage, tell it what action to perform
    if next_agent == WorkflowRoute.LINEAGE:
        intent = state.get("intent")
        if intent == ConversationIntent.GET_LAST_RUN:
            result["lineage_action"] = "latest_run"
        else:
            result["lineage_action"] = "record"

    return result