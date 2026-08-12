from app.core.constants import ConversationIntent
from app.services.conversation_service import (
    ConversationService,
)


def test_understands_last_run_request():
    service = ConversationService()
    result = service.understand("What happened in the last run?")
    assert result.intent == ConversationIntent.GET_LAST_RUN


def test_understands_customer_processing():
    service = ConversationService()
    result = service.understand("Validate the customer file")
    assert result.intent == ConversationIntent.PROCESS_FILE
    assert result.source_type == "customer"


def test_understands_heal_request():
    service = ConversationService()

    result1 = service.understand("Heal")
    assert result1.intent == ConversationIntent.PROCESS_FILE

    result2 = service.understand("repair customer file")
    assert result2.intent == ConversationIntent.PROCESS_FILE
    assert result2.source_type == "customer"

    result3 = service.understand("fix file at data/incoming/bad_customers.csv")
    assert result3.intent == ConversationIntent.PROCESS_FILE
    assert result3.file_path == "data/incoming/bad_customers.csv"


def test_unknown_request():
    service = ConversationService()
    result = service.understand("Tell me a joke")
    assert result.intent == ConversationIntent.UNKNOWN