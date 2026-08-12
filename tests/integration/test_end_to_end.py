import shutil
from pathlib import Path

from app.graph.workflow import build_graph

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_CONFIGS_SRC = _PROJECT_ROOT / "configs"


def test_end_to_end_execution_creates_logs(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    tmp_configs = tmp_path / "configs"
    shutil.copytree(_CONFIGS_SRC, tmp_configs)

    monkeypatch.setattr(
        "app.core.config.settings.configs_dir",
        str(tmp_configs),
    )
    import app.services.config_service as cs_module
    monkeypatch.setattr(
        cs_module.settings,
        "configs_dir",
        str(tmp_configs),
    )

    data_directory = Path("data") / "incoming"
    data_directory.mkdir(parents=True)

    customer_file = data_directory / "customer_valid.csv"
    customer_file.write_text(
        "customer_id,name,email\n"
        "C001,Alice,alice@example.com\n"
        "C002,Bob,bob@example.com\n"
        "C003,Charlie,charlie@example.com\n",
        encoding="utf-8",
    )

    graph = build_graph()

    result = graph.invoke(
        {
            "run_id": "RUN-E2E-001",
            "user_message": "Validate the customer file",
            "source_type": "customer",
            "file_path": str(customer_file),
            "healing_attempts": 0,
            "healing_actions": [],
        }
    )

    assert result["status"] in ("success", "warning"), (
        f"Expected 'success' or 'warning' but got '{result.get('status')}'. "
        f"Errors: {result.get('errors')}"
    )

    assert result["final_response"]

    log_file = Path("logs") / "agent_execution.log"
    assert log_file.exists()

    log_content = log_file.read_text(encoding="utf-8")
    assert "conversational_agent" in log_content
    assert "orchestrator_agent" in log_content
    assert "config_agent" in log_content
    assert "validation_agent" in log_content


def test_end_to_end_self_healing_pipeline(tmp_path, monkeypatch):
    """
    Integration test for Agent 5 Self-Healing:
    Passes a semicolon-delimited CSV missing the 'country' column.
    1. Agent 4 (Validation) fails due to wrong delimiter.
    2. Agent 2 routes to Agent 5 (Self-Healing).
    3. Agent 5 auto-fixes delimiter, fills missing 'country' column with default 'India',
       saves healed file to data/healed/, and updates file_path in state.
    4. Agent 2 routes back to Agent 4 (Validation).
    5. Agent 4 validates healed CSV successfully!
    6. Agent 6 logs lineage, pipeline completes with self-healing report.
    """
    monkeypatch.chdir(tmp_path)

    tmp_configs = tmp_path / "configs"
    shutil.copytree(_CONFIGS_SRC, tmp_configs)

    monkeypatch.setattr("app.core.config.settings.configs_dir", str(tmp_configs))
    import app.services.config_service as cs_module
    monkeypatch.setattr(cs_module.settings, "configs_dir", str(tmp_configs))

    data_dir = Path("data") / "incoming"
    data_dir.mkdir(parents=True)

    semicolon_file = data_dir / "bad_delimiter_customers.csv"
    semicolon_file.write_text(
        "customer_id;name;email;age\n"
        "C001;Dev Patel;dev@example.com;29\n"
        "C002;Sara Khan;sara@example.com;32\n",
        encoding="utf-8",
    )

    graph = build_graph()

    result = graph.invoke(
        {
            "run_id": "RUN-HEAL-001",
            "user_message": "Validate customer file at data/incoming/bad_delimiter_customers.csv",
            "source_type": "customer",
            "file_path": str(semicolon_file),
            "healing_attempts": 0,
            "healing_actions": [],
        }
    )

    assert result["status"] in ("success", "warning")
    assert result["healing_status"] == "repaired"
    assert len(result["healing_actions"]) >= 1
    assert "with self-healing applied" in result["final_response"]
    assert Path(result["file_path"]).exists()
    assert "healed_" in Path(result["file_path"]).name


def test_end_to_end_customer_missing_country_healing(tmp_path, monkeypatch):
    """
    Integration test specifically verifying customer_missing_country.csv:
    1. Validation flags missing optional 'country' field (warning).
    2. Orchestrator routes to Self-Healing Agent.
    3. Self-Healing Agent auto-fills 'country' with default 'India', saves file to data/healed/healed_customer_missing_country.csv.
    4. Validation Agent re-validates healed file -> SUCCESS.
    5. Saves validated file to data/processed/processed_customer_missing_country.csv.
    """
    monkeypatch.chdir(tmp_path)

    tmp_configs = tmp_path / "configs"
    shutil.copytree(_CONFIGS_SRC, tmp_configs)

    monkeypatch.setattr("app.core.config.settings.configs_dir", str(tmp_configs))
    import app.services.config_service as cs_module
    monkeypatch.setattr(cs_module.settings, "configs_dir", str(tmp_configs))

    data_dir = Path("data") / "incoming"
    data_dir.mkdir(parents=True)

    missing_country_file = data_dir / "customer_missing_country.csv"
    missing_country_file.write_text(
        "customer_id,name,email,age\n"
        "C001,Harsh Jain,harsh@example.com,25\n"
        "C002,Rahul Sharma,rahul@example.com,30\n",
        encoding="utf-8",
    )

    graph = build_graph()

    result = graph.invoke(
        {
            "run_id": "RUN-HEAL-MISSING-COUNTRY",
            "user_message": "Heal customer_missing_country.csv",
            "source_type": "customer",
            "file_path": str(missing_country_file),
            "healing_attempts": 0,
            "healing_actions": [],
        }
    )

    assert result["status"] in ("success", "warning")
    assert result["healing_status"] == "repaired"
    assert any("country" in action for action in result["healing_actions"])
    assert "with self-healing applied" in result["final_response"]

    # Verify healed file exists in data/healed/
    healed_path = Path("data/healed/healed_customer_missing_country.csv")
    assert healed_path.exists()
    healed_content = healed_path.read_text(encoding="utf-8")
    assert "country" in healed_content
    assert "India" in healed_content

    # Verify processed file exists in data/processed/
    processed_path = Path("data/processed/processed_customer_missing_country.csv")
    assert processed_path.exists()