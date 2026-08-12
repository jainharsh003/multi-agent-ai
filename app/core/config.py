from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Absolute path to the project root (the directory containing this file's
# grandparent: app/core/config.py → app/core → app → project_root)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    # Application
    app_name: str = "Multi-Agent AI System"
    app_env: str = "development"
    debug: bool = True

    # LLM
    llm_provider: str = "ollama"
    llm_model: str = "qwen2.5:7b"
    llm_temperature: float = 0.0

    # Self-healing
    max_healing_retries: int = Field(default=3, ge=0, le=10)

    # Data directories
    data_incoming_dir: str = "data/incoming"
    data_processed_dir: str = "data/processed"
    data_failed_dir: str = "data/failed"
    data_healed_dir: str = "data/healed"

    # Configs directory (absolute, so it works regardless of CWD)
    configs_dir: str = str(_PROJECT_ROOT / "configs")

    # Logging
    log_dir: str = "logs"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=str(_PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()