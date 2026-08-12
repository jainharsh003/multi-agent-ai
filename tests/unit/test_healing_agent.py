from app.agents.config_agent import config_agent
from app.agents.healing_agent import healing_agent


def test_healing_agent_repairs_missing_country():

    state = {
        "run_id": "RUN-004",
        "source_type": "customer",
        "file_path": (
            "data/incoming/customer_missing_country.csv"
        ),
        "healing_attempts": 0,
        "healing_actions": [],
    }

    config_result = config_agent(state)

    state.update(config_result)

    result = healing_agent(state)

    assert result["current_agent"] == "healing_agent"

    assert result["healing_status"] == "repaired"

    assert "processed_data" in result

    assert (
        result["processed_data"].iloc[0]["country"]
        == "India"
    )

    assert len(result["healing_actions"]) == 1