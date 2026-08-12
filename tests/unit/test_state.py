from app.graph.state import AgentState


def test_agent_state_creation():
    state: AgentState = {
        "run_id": "RUN-001",
        "user_message": "Validate customer.csv",
        "intent": "validate_data",
        "file_name": "customer.csv",
        "healing_attempts": 0,
    }

    assert state["run_id"] == "RUN-001"
    assert state["intent"] == "validate_data"
    assert state["healing_attempts"] == 0