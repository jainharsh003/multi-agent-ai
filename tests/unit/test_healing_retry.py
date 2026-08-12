from app.services.healing_service import HealingService


def test_missing_file_should_retry():

    service = HealingService(max_retries=3)

    file_path = "data/incoming/does_not_exist.csv"

    assert service.should_retry_file(
        file_path,
        healing_attempts=0,
    )

    assert service.should_retry_file(
        file_path,
        healing_attempts=1,
    )

    assert service.should_retry_file(
        file_path,
        healing_attempts=2,
    )


def test_missing_file_should_stop_after_three_attempts():

    service = HealingService(max_retries=3)

    file_path = "data/incoming/does_not_exist.csv"

    assert not service.should_retry_file(
        file_path,
        healing_attempts=3,
    )