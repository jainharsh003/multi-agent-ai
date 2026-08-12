from pathlib import Path
from app.agents.config_agent import config_agent
from app.agents.validation_agent import validation_agent


def test_validation_agent_with_valid_file():
    state = {
        "run_id": "RUN-003",
        "source_type": "customer",
        "file_path": "data/incoming/customer_valid.csv",
    }

    config_result = config_agent(state)
    state.update(config_result)

    validation_result = validation_agent(state)

    assert validation_result["current_agent"] == "validation_agent"
    assert validation_result["status"] == "success"
    assert validation_result["validation_report"]["total_records"] == 3
    assert "processed_file_path" in validation_result
    assert Path(validation_result["processed_file_path"]).exists()
    assert "processed_" in Path(validation_result["processed_file_path"]).name


def test_validation_agent_saves_failed_file():
    state = {
        "run_id": "RUN-FAIL-001",
        "source_type": "customer",
        "file_path": "data/incoming/customer_invalid.csv",
    }

    config_result = config_agent(state)
    state.update(config_result)

    validation_result = validation_agent(state)

    assert validation_result["status"] in ("critical", "failed")
    assert "failed_file_path" in validation_result
    assert Path(validation_result["failed_file_path"]).exists()
    assert "failed_" in Path(validation_result["failed_file_path"]).name