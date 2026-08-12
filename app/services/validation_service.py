import re
from typing import Any

import pandas as pd

from app.models.validation import ValidationIssue, ValidationReport


class ValidationService:

    def validate(
        self,
        data: pd.DataFrame,
        schema: dict[str, Any],
    ) -> ValidationReport:

        errors: list[ValidationIssue] = []
        warnings: list[ValidationIssue] = []

        # --------------------------------------------------
        # Empty file
        # --------------------------------------------------

        if data.empty:

            return ValidationReport(
                status="critical",
                total_records=0,
                valid_records=0,
                is_empty=True,
                errors=[
                    ValidationIssue(
                        issue_type="empty_file",
                        message="Input file is empty.",
                        severity="critical",
                    )
                ],
                summary="Critical: input file is empty.",
            )

        fields = schema.get("fields", {})

        # --------------------------------------------------
        # Missing fields
        # --------------------------------------------------

        for field_name, field_config in fields.items():

            required = field_config.get("required", False)

            if field_name not in data.columns:

                issue = ValidationIssue(
                    field=field_name,
                    issue_type="missing_field",
                    message=f"Field '{field_name}' is missing.",
                    severity="critical" if required else "warning",
                )

                if required:
                    errors.append(issue)
                else:
                    warnings.append(issue)

        # --------------------------------------------------
        # Validate existing fields
        # --------------------------------------------------

        for field_name, field_config in fields.items():

            if field_name not in data.columns:
                continue

            expected_type = field_config.get("type")

            for index, value in data[field_name].items():

                if pd.isna(value):
                    continue

                row_number = index + 2

                # ------------------------------------------
                # Integer validation
                # ------------------------------------------

                if expected_type == "integer":

                    try:
                        numeric_value = int(value)

                        if isinstance(value, float) and not value.is_integer():
                            raise ValueError

                    except (ValueError, TypeError):

                        errors.append(
                            ValidationIssue(
                                row=row_number,
                                field=field_name,
                                issue_type="invalid_type",
                                message=(
                                    f"Expected integer for '{field_name}', "
                                    f"got '{value}'."
                                ),
                                severity="critical",
                            )
                        )

                        continue

                    # --------------------------------------
                    # Range validation
                    # --------------------------------------

                    minimum = field_config.get("min")
                    maximum = field_config.get("max")

                    if minimum is not None and numeric_value < minimum:

                        errors.append(
                            ValidationIssue(
                                row=row_number,
                                field=field_name,
                                issue_type="out_of_range",
                                message=(
                                    f"'{field_name}' value {numeric_value} "
                                    f"is below minimum {minimum}."
                                ),
                                severity="critical",
                            )
                        )

                    if maximum is not None and numeric_value > maximum:

                        errors.append(
                            ValidationIssue(
                                row=row_number,
                                field=field_name,
                                issue_type="out_of_range",
                                message=(
                                    f"'{field_name}' value {numeric_value} "
                                    f"exceeds maximum {maximum}."
                                ),
                                severity="critical",
                            )
                        )

                # ------------------------------------------
                # String validation
                # ------------------------------------------

                elif expected_type == "string":

                    if not isinstance(value, str):

                        warnings.append(
                            ValidationIssue(
                                row=row_number,
                                field=field_name,
                                issue_type="invalid_type",
                                message=(
                                    f"Expected string for '{field_name}'."
                                ),
                                severity="warning",
                            )
                        )

                # ------------------------------------------
                # Email validation
                # ------------------------------------------

                expected_format = field_config.get("format")

                if expected_format == "email":

                    if not isinstance(value, str) or not re.match(
                        r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                        value,
                    ):

                        errors.append(
                            ValidationIssue(
                                row=row_number,
                                field=field_name,
                                issue_type="invalid_format",
                                message=(
                                    f"Invalid email format for '{field_name}'."
                                ),
                                severity="critical",
                            )
                        )

        # --------------------------------------------------
        # Required fields containing null values
        # --------------------------------------------------

        for field_name, field_config in fields.items():

            if field_name not in data.columns:
                continue

            if not field_config.get("required", False):
                continue

            null_rows = data[data[field_name].isna()].index

            for index in null_rows:

                errors.append(
                    ValidationIssue(
                        row=index + 2,
                        field=field_name,
                        issue_type="missing_value",
                        message=(
                            f"Required field '{field_name}' "
                            "contains an empty value."
                        ),
                        severity="critical",
                    )
                )

        # --------------------------------------------------
        # Duplicate records
        # --------------------------------------------------

        duplicate_mask = data.duplicated(keep=False)

        duplicate_count = int(duplicate_mask.sum())

        if duplicate_count > 0:

            warnings.append(
                ValidationIssue(
                    issue_type="duplicate_records",
                    message=(
                        f"{duplicate_count} duplicate records detected."
                    ),
                    severity="warning",
                )
            )

        # --------------------------------------------------
        # Final status
        # --------------------------------------------------

        if errors:

            status = "critical"

        elif warnings:

            status = "warning"

        else:

            status = "success"

        valid_records = len(data) if not errors else 0

        return ValidationReport(
            status=status,
            total_records=len(data),
            valid_records=valid_records,
            errors=errors,
            warnings=warnings,
            duplicate_records=duplicate_count,
            summary=(
                f"Validation completed with status '{status}'. "
                f"{len(errors)} errors and "
                f"{len(warnings)} warnings detected."
            ),
        )