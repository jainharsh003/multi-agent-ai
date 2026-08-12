from app.agents.lineage_agent import lineage_agent


def test_lineage_agent_records_action(tmp_path, monkeypatch):

    from app.services.lineage_service import LineageService

    original_init = LineageService.__init__

    def patched_init(self, log_directory="logs"):
        original_init(
            self,
            log_directory=str(tmp_path),
        )

    monkeypatch.setattr(
        LineageService,
        "__init__",
        patched_init,
    )

    state = {
        "run_id": "RUN-200",
        "lineage_action": "record",
        "lineage_agent_name": "config_agent",
        "lineage_event_action": "load_schema",
        "status": "success",
        "lineage_input": {
            "source_type": "customer"
        },
        "lineage_output": {
            "schema_loaded": True
        },
    }

    result = lineage_agent(state)

    assert result["current_agent"] == "lineage_agent"

    assert len(
        result["lineage_events"]
    ) == 1

    assert (
        result["lineage_events"][0]["agent"]
        == "config_agent"
    )

def test_build_run_summary():

    from app.agents.lineage_agent import build_run_summary

    events = [
        {
            "agent": "config_agent",
            "action": "load_schema",
            "status": "success",
        },
        {
            "agent": "validation_agent",
            "action": "validate_file",
            "status": "warning",
        },
    ]

    summary = build_run_summary(
        "RUN-300",
        events,
    )

    assert "RUN-300" in summary
    assert "config_agent" in summary
    assert "load_schema" in summary
    assert "validation_agent" in summary
    assert "warning" in summary