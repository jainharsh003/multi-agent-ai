from pathlib import Path

from app.core.config import settings


def ensure_directories() -> None:
    directories = [
        settings.data_incoming_dir,
        settings.data_processed_dir,
        settings.data_failed_dir,
        settings.data_healed_dir,
        settings.log_dir,
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)