class WorkflowStatus:
    STARTED = "started"
    RUNNING = "running"
    SUCCESS = "success"
    WARNING = "warning"
    FAILED = "failed"
    CRITICAL = "critical"
    HEALING = "healing"
    ESCALATED = "escalated"


class AgentName:
    CONVERSATIONAL = "conversational_agent"
    ORCHESTRATOR = "orchestrator_agent"
    CONFIG = "config_agent"
    VALIDATION = "validation_agent"
    HEALING = "healing_agent"
    LINEAGE = "lineage_agent"

class HealingStatus:
    NOT_REQUIRED = "not_required"
    REPAIRED = "repaired"
    RETRY = "retry"
    ESCALATED = "escalated"
    FAILED = "failed"


class WorkflowRoute:
    CONFIG = "config"
    VALIDATION = "validation"
    HEALING = "healing"
    LINEAGE = "lineage"
    COMPLETE = "complete"
    ESCALATE = "escalate"


class ConversationIntent:
    PROCESS_FILE = "process_file"
    GET_LAST_RUN = "get_last_run"
    UNKNOWN = "unknown"