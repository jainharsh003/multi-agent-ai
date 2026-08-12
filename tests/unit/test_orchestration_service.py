from app.services.orchestration_service import (
    OrchestrationService,
)


def test_initial_route_is_config():

    service = OrchestrationService()

    result = service.determine_next_step({})

    assert result == "config"


def test_config_success_routes_to_validation():

    service = OrchestrationService()

    state = {
        "current_agent": "config_agent",
        "status": "success",
    }

    result = service.determine_next_step(state)

    assert result == "validation"


def test_validation_success_routes_to_lineage():

    service = OrchestrationService()

    state = {
        "current_agent": "validation_agent",
        "status": "success",
    }

    result = service.determine_next_step(state)

    assert result == "lineage"


def test_validation_critical_routes_to_healing():

    service = OrchestrationService()

    state = {
        "current_agent": "validation_agent",
        "status": "critical",
    }

    result = service.determine_next_step(state)

    assert result == "healing"


def test_healing_repaired_routes_to_validation():

    service = OrchestrationService()

    state = {
        "current_agent": "healing_agent",
        "healing_status": "repaired",
    }

    result = service.determine_next_step(state)

    assert result == "validation"


def test_healing_escalates():

    service = OrchestrationService()

    state = {
        "current_agent": "healing_agent",
        "healing_status": "escalated",
    }

    result = service.determine_next_step(state)

    assert result == "escalate"