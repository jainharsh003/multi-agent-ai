from app.core.constants import (
    ConversationIntent,
    WorkflowRoute,
    WorkflowStatus,
)


class OrchestrationService:
    """
    Agent 2 — Orchestration Agent service.

    Coordinates all sub-agents (Agent 3, 4, 5, 6) based on pipeline state.
    Does NOT touch data directly — only determines the next step.
    """

    def determine_next_step(
        self,
        state: dict,
    ) -> str:

        status = state.get(
            "status",
            WorkflowStatus.STARTED,
        )

        current_agent = state.get("current_agent")

        # --------------------------------------------------
        # Initial request
        # --------------------------------------------------

        if not current_agent:
            return WorkflowRoute.CONFIG

        # --------------------------------------------------
        # Agent 1 — Conversational Agent
        # --------------------------------------------------

        if current_agent == "conversational_agent":

            intent = state.get("intent")

            if intent == ConversationIntent.PROCESS_FILE:
                return WorkflowRoute.CONFIG

            if intent == ConversationIntent.GET_LAST_RUN:
                return WorkflowRoute.LINEAGE

            return WorkflowRoute.ESCALATE

        # --------------------------------------------------
        # Agent 3 — Config Agent
        # --------------------------------------------------

        if current_agent == "config_agent":

            if status == WorkflowStatus.SUCCESS:
                return WorkflowRoute.VALIDATION

            return WorkflowRoute.ESCALATE

        # --------------------------------------------------
        # Agent 4 — Validation Agent
        # --------------------------------------------------

        if current_agent == "validation_agent":

            if status == WorkflowStatus.SUCCESS:
                return WorkflowRoute.LINEAGE

            if status == WorkflowStatus.WARNING:
                # If optional fields are missing or null (warning status) and healing hasn't run yet,
                # route to Agent 5 so it auto-fills schema defaults and saves to data/healed/
                healing_attempts = state.get("healing_attempts", 0)
                if healing_attempts == 0:
                    return WorkflowRoute.HEALING
                return WorkflowRoute.LINEAGE

            # Both CRITICAL and FAILED (missing file, empty file, delimiter error, schema errors)
            # route to Agent 5 (Self-Healing) for automatic repair
            if status in (WorkflowStatus.CRITICAL, WorkflowStatus.FAILED):
                return WorkflowRoute.HEALING

            return WorkflowRoute.ESCALATE

        # --------------------------------------------------
        # Agent 5 — Healing Agent
        # --------------------------------------------------

        if current_agent == "healing_agent":

            healing_status = state.get("healing_status")

            # Data was successfully repaired -> re-run Agent 4 (Validation)
            if healing_status == "repaired":
                return WorkflowRoute.VALIDATION

            # Missing/empty file retry -> re-run Agent 5 (Healing)
            if healing_status == "retry":
                return WorkflowRoute.HEALING

            if healing_status == "escalated":
                return WorkflowRoute.ESCALATE

            if healing_status == "not_required":
                return WorkflowRoute.LINEAGE

            return WorkflowRoute.ESCALATE

        # --------------------------------------------------
        # Agent 6 — Lineage Agent
        # --------------------------------------------------

        if current_agent == "lineage_agent":
            return WorkflowRoute.COMPLETE

        return WorkflowRoute.ESCALATE