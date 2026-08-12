from app.core.constants import AgentName, WorkflowStatus
from app.graph.state import AgentState
from app.services.config_service import (
    ConfigNotFoundError,
    ConfigService,
    InvalidConfigError,
)


def config_agent(state: AgentState) -> dict:
    """
    Agent 3 — Config-Driven Agent.

    Loads the schema associated with the requested data source.
    """

    source_type = state.get("source_type")

    if not source_type:
        return {
            "current_agent": AgentName.CONFIG,
            "status": WorkflowStatus.FAILED,
            "errors": ["source_type is required"],
        }

    config_service = ConfigService()

    try:
        schema = config_service.load_schema(source_type)

        return {
            "current_agent": AgentName.CONFIG,
            "schema": schema,
            "status": WorkflowStatus.SUCCESS,
        }

    except ConfigNotFoundError as exc:
        return {
            "current_agent": AgentName.CONFIG,
            "status": WorkflowStatus.FAILED,
            "errors": [str(exc)],
        }

    except InvalidConfigError as exc:
        return {
            "current_agent": AgentName.CONFIG,
            "status": WorkflowStatus.FAILED,
            "errors": [str(exc)],
        }