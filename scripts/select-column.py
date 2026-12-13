#!/usr/bin/env python3

import csv
import json
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = BASE_DIR / "jmeter" / "users.csv"
STATE_FILE = BASE_DIR / "data" / "column-state.json"


def load_csv_columns() -> list[str]:
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_FILE}")

    with CSV_FILE.open(mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        headers = next(reader, None)

    if not headers:
        raise ValueError("CSV file is empty or has no header.")

    columns = [col.strip() for col in headers if col.strip()]
    if not columns:
        raise ValueError("No valid CSV columns found.")

    return columns


def load_used_columns() -> list[str]:
    if not STATE_FILE.exists():
        return []

    with STATE_FILE.open(mode="r", encoding="utf-8") as file:
        state = json.load(file)

    if not isinstance(state, dict) or not isinstance(state.get("used_columns", []), list):
        raise ValueError("Invalid format in column-state.json.")

    return state.get("used_columns", [])


def select_next_column(columns: list[str], used_columns: list[str]) -> str:
    used_set = set(used_columns)
    for column in columns:
        if column not in used_set:
            return column

    raise RuntimeError("All CSV columns have already been used. No unused columns remain.")


def write_github_output(selected_column: str) -> None:
    github_output = os.environ.get("GITHUB_OUTPUT")
    if not github_output:
        raise RuntimeError("GITHUB_OUTPUT environment variable is missing.")

    with open(github_output, mode="a", encoding="utf-8") as output:
        output.write(f"column={selected_column}\n")


def main() -> None:
    columns = load_csv_columns()
    used_columns = load_used_columns()
    selected_column = select_next_column(columns, used_columns)

    write_github_output(selected_column)
    print(f"Selected column: {selected_column}")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
