import re

from app.core.constants import ConversationIntent
from app.models.conversation import StructuredRequest


class ConversationService:

    def understand(
        self,
        message: str,
    ) -> StructuredRequest:

        normalized = message.strip().lower()

        # --------------------------------------------------
        # Last-run / lineage queries
        # --------------------------------------------------

        last_run_keywords = [
            "what happened in the last run",
            "last run",
            "previous run",
            "what happened previously",
            "show me the last run",
            "show logs",
            "show history",
            "run history",
            "lineage",
        ]

        if any(keyword in normalized for keyword in last_run_keywords):
            return StructuredRequest(
                intent=ConversationIntent.GET_LAST_RUN
            )

        # --------------------------------------------------
        # File processing & Self-Healing requests
        # --------------------------------------------------

        process_keywords = [
            "heal",
            "self-heal",
            "repair",
            "fix",
            "autofill",
            "validate",
            "process",
            "check",
            "run",
            "upload",
            "analyze",
            "scan",
        ]

        if any(keyword in normalized for keyword in process_keywords):
            source_type = None
            file_path = None

            # Detect source type
            if "customer" in normalized:
                source_type = "customer"
            elif "order" in normalized:
                source_type = "order"
            elif "product" in normalized:
                source_type = "product"

            # Extract explicit file path from message
            path_match = re.search(
                r"(?:at|file|path)?\s*([a-zA-Z0-9_\-\\/]+\.csv)",
                normalized,
            )
            if path_match:
                extracted = path_match.group(1).replace("\\", "/")
                # Ignore plain keywords matching .csv pattern
                if "/" in extracted or "\\" in extracted or extracted.endswith(".csv"):
                    file_path = extracted

            return StructuredRequest(
                intent=ConversationIntent.PROCESS_FILE,
                source_type=source_type,
                file_path=file_path,
                parameters={
                    "original_message": message
                },
            )

        # --------------------------------------------------
        # Unknown
        # --------------------------------------------------

        return StructuredRequest(
            intent=ConversationIntent.UNKNOWN,
            parameters={
                "original_message": message
            },
        )