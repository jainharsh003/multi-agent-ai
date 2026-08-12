from app.core.constants import WorkflowStatus


class ResponseService:
    """
    Translates pipeline status and results into clear plain English for Agent 1.
    """

    def build_response(
        self,
        state: dict,
    ) -> str:

        status = state.get("status")
        healing_actions = state.get("healing_actions", [])

        if status in (WorkflowStatus.SUCCESS, WorkflowStatus.WARNING):
            parts = []

            if healing_actions:
                parts.append(
                    f"Processing completed with self-healing applied ({len(healing_actions)} action(s) performed)."
                )
            else:
                parts.append("Processing completed successfully.")

            validation_report = state.get("validation_report")

            if validation_report:
                total = validation_report.get("total_records", 0)
                errors = validation_report.get("errors", [])
                warnings = validation_report.get("warnings", [])
                parts.append(
                    f"Checked {total} records. Found {len(errors)} errors and {len(warnings)} warnings."
                )
            elif state.get("lineage_summary"):
                parts.append(state.get("lineage_summary"))

            return " ".join(parts)

        if status == WorkflowStatus.ESCALATED:
            errors = state.get("errors", [])
            actions_summary = ""
            if healing_actions:
                actions_summary = (
                    f" Self-healing attempted the following actions: {'; '.join(healing_actions)}."
                )

            if errors:
                return (
                    f"The workflow was escalated due to unresolvable issues: "
                    + " ".join(str(e) for e in errors)
                    + actions_summary
                )

            return (
                "The workflow was escalated because the issue could not be resolved automatically."
                + actions_summary
            )

        errors = state.get("errors", [])

        if errors:
            return "The operation failed: " + " ".join(str(error) for error in errors)

        return "The operation could not be completed."