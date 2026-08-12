import pandas as pd

from app.services.config_service import ConfigService
from app.services.validation_service import ValidationService


def get_customer_schema():

    config_service = ConfigService()

    return config_service.load_schema("customer")


def test_valid_customer_data():

    data = pd.DataFrame(
        [
            {
                "customer_id": "C001",
                "name": "Harsh Jain",
                "email": "harsh@example.com",
                "age": 25,
                "country": "India",
            }
        ]
    )

    service = ValidationService()

    report = service.validate(
        data=data,
        schema=get_customer_schema(),
    )

    assert report.status == "success"
    assert len(report.errors) == 0


def test_invalid_age():

    data = pd.DataFrame(
        [
            {
                "customer_id": "C001",
                "name": "Harsh Jain",
                "email": "harsh@example.com",
                "age": 150,
                "country": "India",
            }
        ]
    )

    service = ValidationService()

    report = service.validate(
        data=data,
        schema=get_customer_schema(),
    )

    assert report.status == "critical"
    assert len(report.errors) == 1
    assert report.errors[0].issue_type == "out_of_range"


def test_duplicate_records():

    data = pd.DataFrame(
        [
            {
                "customer_id": "C001",
                "name": "Harsh Jain",
                "email": "harsh@example.com",
                "age": 25,
                "country": "India",
            },
            {
                "customer_id": "C001",
                "name": "Harsh Jain",
                "email": "harsh@example.com",
                "age": 25,
                "country": "India",
            },
        ]
    )

    service = ValidationService()

    report = service.validate(
        data=data,
        schema=get_customer_schema(),
    )

    assert report.status == "warning"
    assert report.duplicate_records == 2