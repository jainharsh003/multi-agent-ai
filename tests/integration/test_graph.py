from app.graph.workflow import build_graph


def test_graph_loads_and_validates_customer_file():

    graph = build_graph()

    initial_state = {
        "run_id": "RUN-GRAPH-001",
        "user_message": (
            "Validate the customer file"
        ),
        "source_type": "customer",
        "file_path": (
            "data/incoming/customer_valid.csv"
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
        == 3
    )