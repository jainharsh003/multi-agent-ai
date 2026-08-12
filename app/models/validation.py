from typing import Any

from pydantic import BaseModel, Field


class ValidationIssue(BaseModel):
    row: int | None = None
    field: str | None = None
    issue_type: str
    message: str
    severity: str


class ValidationReport(BaseModel):
    status: str

    total_records: int = 0
    valid_records: int = 0

    errors: list[ValidationIssue] = Field(default_factory=list)
    warnings: list[ValidationIssue] = Field(default_factory=list)

    duplicate_records: int = 0
    is_empty: bool = False

    summary: str = ""