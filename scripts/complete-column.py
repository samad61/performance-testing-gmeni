#!/usr/bin/env python3

import json
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STATE_FILE = BASE_DIR / "data" / "column-state.json"


def main() -> None:
    selected_column = os.environ.get("SELECTED_COLUMN", "").strip()
    if not selected_column:
        raise RuntimeError("SELECTED_COLUMN environment variable is missing or empty.")

    if STATE_FILE.exists():
        with STATE_FILE.open(mode="r", encoding="utf-8") as file:
            state = json.load(file)
    else:
        state = {"used_columns": []}

    if not isinstance(state, dict) or not isinstance(state.get("used_columns", []), list):
        raise ValueError("Invalid format in column-state.json.")

    used_columns = state.setdefault("used_columns", [])

    if selected_column not in used_columns:
        used_columns.append(selected_column)
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with STATE_FILE.open(mode="w", encoding="utf-8") as file:
            json.dump(state, file, indent=2)
            file.write("\n")
        print(f"Marked column '{selected_column}' as completed.")
    else:
        print(f"Column '{selected_column}' was already marked as completed.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
