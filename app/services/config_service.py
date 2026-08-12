from pathlib import Path
from typing import Any

import yaml

from app.core.config import settings


class ConfigNotFoundError(Exception):
    """Raised when a configuration file does not exist."""


class InvalidConfigError(Exception):
    """Raised when a configuration file is invalid."""


class ConfigService:
    """
    Agent 3 — Config-Driven Agent service.

    Loads YAML schema files from the configs directory.  The directory is
    resolved once at import time from ``settings.configs_dir``, which is an
    absolute path anchored to the project root.  This means the service works
    correctly regardless of the current working directory — including when
    pytest monkeypatches ``chdir`` during integration tests.
    """

    def __init__(self, config_directory: str | None = None):
        # Default to the absolute path from settings; callers may override for
        # testing by passing an explicit directory.
        self.config_directory = Path(
            config_directory if config_directory is not None else settings.configs_dir
        )

    def load_schema(self, source_type: str) -> dict[str, Any]:
        """
        Load a schema configuration for a given source type.
        """

        config_file = self.config_directory / f"{source_type}.yaml"

        if not config_file.exists():
            raise ConfigNotFoundError(
                f"No configuration found for source: {source_type}"
            )

        try:
            with config_file.open("r", encoding="utf-8") as file:
                config = yaml.safe_load(file)
        except yaml.YAMLError as exc:
            raise InvalidConfigError(
                f"Invalid YAML configuration: {config_file}"
            ) from exc

        if not isinstance(config, dict):
            raise InvalidConfigError(
                f"Configuration must contain a YAML object: {config_file}"
            )

        return config