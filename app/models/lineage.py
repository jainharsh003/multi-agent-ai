from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class LineageEvent(BaseModel):
    run_id: str
    timestamp: datetime
    agent: str
    action: str
    status: str

    input_data: dict[str, Any] = Field(default_factory=dict)
    output_data: dict[str, Any] = Field(default_factory=dict)

    error: str | None = None

    duration_ms: float | None = None