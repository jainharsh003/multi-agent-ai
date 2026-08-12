from pathlib import Path
import pandas as pd

from app.services.config_service import ConfigService
from app.services.healing_service import HealingService


def get_customer_schema():
    return ConfigService().load_schema("customer")


def test_heal_missing_optional_field():
    data = pd.DataFrame(
        [
            {
                "customer_id": "C001",
                "name": "Harsh Jain",
                "email": "harsh@example.com",
                "age": 25,
            }
        ]
    )

    service = HealingService(max_retries=3)

    healed_data, actions = service.heal_schema_and_missing_values(
        data=data,
        schema=get_customer_schema(),
    )

    assert "country" in healed_data.columns
    assert healed_data.iloc[0]["country"] == "India"
    assert len(actions) == 1


def test_heal_null_value_in_optional_field():
    data = pd.DataFrame(
        [
            {
                "customer_id": "C001",
                "name": "Alice",
                "email": "alice@example.com",
                "age": 28,
                "country": None,
            }
        ]
    )

    service = HealingService(max_retries=3)

    healed_data, actions = service.heal_schema_and_missing_values(
        data=data,
        schema=get_customer_schema(),
    )

    assert healed_data.iloc[0]["country"] == "India"
    assert len(actions) == 1


def test_detect_and_fix_delimiter(tmp_path):
    # Write a semicolon-separated file
    semicolon_file = tmp_path / "customers_semicolon.csv"
    semicolon_file.write_text(
        "customer_id;name;email;age;country\n"
        "C001;Bob;bob@example.com;30;USA\n",
        encoding="utf-8",
    )

    service = HealingService(max_retries=3)
    schema = get_customer_schema()  # expects ','

    df, detected_delim, action = service.detect_and_fix_delimiter(
        file_path=str(semicolon_file),
        schema=schema,
    )

    assert df is not None
    assert detected_delim == ";"
    assert "Corrected CSV delimiter" in action
    assert len(df) == 1
    assert "name" in df.columns