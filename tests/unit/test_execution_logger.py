from pathlib import Path

from app.graph.workflow import build_graph
from app.services.execution_logger import ExecutionLogger


def test_execution_logger_creates_log(
    tmp_path,
):
    logger = ExecutionLogger(
        log_directory=str(tmp_path)
    )

    logger.log(
        run_id="RUN-001",
        agent="config_agent",
        action="completed",
        input_data={
            "source_type": "customer"
        },
        output_data={
            "schema_loaded": True
        },
        status="success",
    )

    log_file = (
        Path(tmp_path)
        / "agent_execution.log"
    )

    assert log_file.exists()

    content = log_file.read_text(
        encoding="utf-8"
    )

    assert "RUN-001" in content
    assert "config_agent" in content
    assert "schema_loaded" in content


def test_graph_loads_and_validates_customer_file():

    graph = build_graph()

    initial_state = {
        "run_id": "RUN-GRAPH-001",
        "user_message": (
            "Validate the customer file"
        ),
        "source_type": "customer",
        "file_path": (
            "data/incoming/sample_customers.csv"
        ),
        "healing_attempts": 0,
        "healing_actions": [],
    }

    result = graph.invoke(
        initial_state
    )

    assert result["status"] == "success"

    assert (
        result["validation_report"]
        ["total_records"]
        >= 1
    )

    assert result["final_response"]

    assert (
        "successfully"
        in result["final_response"]
        .lower()
    )