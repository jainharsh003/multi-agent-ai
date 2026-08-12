from app.services.lineage_service import LineageService


def test_record_and_read_lineage_event(tmp_path):

    service = LineageService(
        log_directory=str(tmp_path)
    )

    service.record_event(
        run_id="RUN-001",
        agent="config_agent",
        action="load_schema",
        status="success",
        input_data={
            "source_type": "customer"
        },
        output_data={
            "schema_loaded": True
        },
    )

    events = service.get_run_events(
        "RUN-001"
    )

    assert len(events) == 1

    event = events[0]

    assert event["run_id"] == "RUN-001"
    assert event["agent"] == "config_agent"
    assert event["action"] == "load_schema"
    assert event["status"] == "success"


def test_lineage_preserves_event_order(tmp_path):

    service = LineageService(
        log_directory=str(tmp_path)
    )

    service.record_event(
        run_id="RUN-002",
        agent="config_agent",
        action="load_schema",
        status="success",
    )

    service.record_event(
        run_id="RUN-002",
        agent="validation_agent",
        action="validate_file",
        status="success",
    )

    service.record_event(
        run_id="RUN-002",
        agent="healing_agent",
        action="repair",
        status="repaired",
    )

    events = service.get_run_events(
        "RUN-002"
    )

    assert len(events) == 3

    assert events[0]["agent"] == "config_agent"
    assert events[1]["agent"] == "validation_agent"
    assert events[2]["agent"] == "healing_agent"

def test_get_latest_run_id(tmp_path):

    service = LineageService(
        log_directory=str(tmp_path)
    )

    service.record_event(
        run_id="RUN-100",
        agent="config_agent",
        action="load_schema",
        status="success",
    )

    service.record_event(
        run_id="RUN-101",
        agent="validation_agent",
        action="validate",
        status="success",
    )

    latest = service.get_latest_run_id()

    assert latest in {
        "RUN-100",
        "RUN-101",
    }