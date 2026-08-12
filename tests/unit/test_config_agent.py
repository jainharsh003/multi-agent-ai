from app.agents.config_agent import config_agent


def test_config_agent_loads_customer_schema():

    state = {
        "run_id": "RUN-001",
        "source_type": "customer",
    }

    result = config_agent(state)

    assert result["current_agent"] == "config_agent"
    assert result["status"] == "success"

    assert "schema" in result

    assert result["schema"]["source_name"] == "customer"
    assert result["schema"]["file_type"] == "csv"

    assert "customer_id" in result["schema"]["fields"]

def test_config_agent_handles_missing_schema():

    state = {
        "run_id": "RUN-002",
        "source_type": "unknown_source",
    }

    result = config_agent(state)

    assert result["current_agent"] == "config_agent"
    assert result["status"] == "failed"

    assert "errors" in result
    assert len(result["errors"]) == 1