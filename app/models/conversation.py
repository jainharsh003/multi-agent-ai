from typing import Any

from pydantic import BaseModel, Field


class UserRequest(BaseModel):
    message: str


class StructuredRequest(BaseModel):
    intent: str
    source_type: str | None = None
    file_path: str | None = None
    parameters: dict[str, Any] = Field(
        default_factory=dict
    )


class AgentResponse(BaseModel):
    message: str
    status: str
    run_id: str | None = None