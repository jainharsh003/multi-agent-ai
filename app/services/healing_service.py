import shutil
from pathlib import Path
from typing import Any

import pandas as pd


class HealingService:
    """
    Service for Agent 5 (Self-Healing Agent).

    Implements automatic repairs for known data pipeline failures:
    1. Retrying missing or empty input files (up to max_retries).
    2. Auto-detecting and correcting wrong CSV delimiters (e.g. ';', '\\t', '|').
    3. Auto-filling missing optional fields and null values using schema defaults.
    4. Persisting healed CSV files to disk for pipeline re-validation and lineage.
    """

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries

    def should_retry_file(
        self,
        file_path: str,
        healing_attempts: int,
    ) -> bool:
        """
        Returns True if the file does not exist or is empty (0 bytes),
        and maximum retry attempts have not been exceeded.
        """
        p = Path(file_path)
        if not p.exists() or p.stat().st_size == 0:
            return healing_attempts < self.max_retries
        return False

    def detect_and_fix_delimiter(
        self,
        file_path: str,
        schema: dict[str, Any],
    ) -> tuple[pd.DataFrame | None, str | None, str | None]:
        """
        Attempts to detect if the CSV uses a different delimiter than specified
        in the schema (e.g. ';' or '\\t' or '|' instead of ',').
        Returns (data_df, detected_delimiter, action_description).
        """
        p = Path(file_path)
        if not p.exists() or p.stat().st_size == 0:
            return None, None, None

        expected_fields = list(schema.get("fields", {}).keys())
        specified_delim = schema.get("delimiter", ",")

        try:
            with p.open("r", encoding="utf-8") as f:
                first_line = f.readline().strip()
        except Exception:
            return None, None, None

        if not first_line:
            return None, None, None

        # Check candidate delimiters
        candidates = [",", ";", "\t", "|"]
        best_delim = None
        best_matches = 0

        for delim in candidates:
            parts = [part.strip().strip('"') for part in first_line.split(delim)]
            matches = sum(1 for field in expected_fields if field in parts)
            if matches > best_matches:
                best_matches = matches
                best_delim = delim

        # If a non-specified delimiter matched more expected header fields, fix it
        if best_delim and best_delim != specified_delim and best_matches >= 2:
            try:
                data = pd.read_csv(file_path, delimiter=best_delim)
                action = (
                    f"Corrected CSV delimiter from '{specified_delim}' to '{best_delim}' "
                    f"for file '{file_path}'."
                )
                return data, best_delim, action
            except Exception:
                pass

        return None, None, None

    def heal_schema_and_missing_values(
        self,
        data: pd.DataFrame,
        schema: dict[str, Any],
    ) -> tuple[pd.DataFrame, list[str]]:
        """
        Auto-fills missing schema columns and null values in columns
        using specified schema default values (or standard type fallbacks).
        """
        healed_data = data.copy()
        actions: list[str] = []

        fields = schema.get("fields", {})

        for field_name, field_config in fields.items():
            required = field_config.get("required", False)
            default = field_config.get("default")

            # Determine fallback value if null or missing
            if default is None:
                if not required:
                    ftype = field_config.get("type", "string")
                    default = 0 if ftype == "integer" else ""
                else:
                    default = None

            # Case A: Entire field column is missing in CSV DataFrame
            if field_name not in healed_data.columns:
                if default is not None:
                    healed_data[field_name] = default
                    actions.append(
                        f"Added missing field '{field_name}' with default value '{default}'."
                    )
                continue

            # Case B: Column exists but contains null/NaN values
            null_mask = healed_data[field_name].isna()
            if null_mask.any() and default is not None:
                count = int(null_mask.sum())
                healed_data.loc[null_mask, field_name] = default
                actions.append(
                    f"Filled {count} missing value(s) in field '{field_name}' with default '{default}'."
                )

        return healed_data, actions

    def save_healed_file(
        self,
        data: pd.DataFrame,
        original_file_path: str,
        healed_dir: str = "data/healed",
    ) -> str:
        """
        Saves healed DataFrame to the healed directory and returns the new file path.
        """
        out_dir = Path(healed_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        orig_filename = Path(original_file_path).name
        healed_path = out_dir / f"healed_{orig_filename}"

        data.to_csv(healed_path, index=False)
        return str(healed_path).replace("\\", "/")