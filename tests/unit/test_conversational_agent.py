from app.agents.conversational_agent import (
    conversational_agent,
)


def test_conversational_agent_creates_structured_request():

    state = {
        "user_message": (
            "Validate the customer file"
        )
    }

    result = conversational_agent(state)

    assert (
        result["current_agent"]
        == "conversational_agent"
    )

    assert result["intent"] == "process_file"

    assert (
        result["structured_request"]
        ["source_type"]
        == "customer"
    )

    assert result["run_id"].startswith(
        "RUN-"
    )