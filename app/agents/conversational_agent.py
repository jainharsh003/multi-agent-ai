from pathlib import Path
from uuid import uuid4

from app.core.config import settings
from app.core.constants import (
    AgentName,
    ConversationIntent,
    WorkflowStatus,
)
from app.graph.state import AgentState
from app.services.conversation_service import (
    ConversationService,
)


def conversational_agent(
    state: AgentState,
) -> dict:

    message = state.get("user_message", "")

    if not message:
        return {
            "current_agent": AgentName.CONVERSATIONAL,
            "status": WorkflowStatus.FAILED,
            "errors": ["user_message is required"],
        }

    service = ConversationService()

    request = service.understand(message)

    run_id = state.get("run_id")
    if not run_id:
        run_id = f"RUN-{uuid4().hex[:8].upper()}"

    # Carry over source_type and file_path from state (set via API) or
    # fall back to whatever the conversation service parsed.
    source_type = state.get("source_type") or request.source_type or "customer"
    file_path = state.get("file_path") or request.file_path

    # Fallback file discovery if file_path is missing for file processing/healing
    if not file_path and request.intent == ConversationIntent.PROCESS_FILE:
        incoming_dir = Path(settings.data_incoming_dir)
        if incoming_dir.exists():
            candidates = list(incoming_dir.glob(f"*{source_type}*.csv")) or list(incoming_dir.glob("*.csv"))
            if candidates:
                # Select the most recent file in data/incoming
                file_path = str(sorted(candidates, key=lambda f: f.stat().st_mtime, reverse=True)[0]).replace("\\", "/")

    result: dict = {
        "current_agent": AgentName.CONVERSATIONAL,
        "run_id": run_id,
        "intent": request.intent,
        "structured_request": request.model_dump(),
        "status": WorkflowStatus.SUCCESS,
        "source_type": source_type,
    }

    if file_path:
        result["file_path"] = file_path

    return result