"""Data loading utilities for the EduPro Online Platform Excel workbook.

All reads are strictly read-only so the source workbook in ``dataset/`` is
never modified. Includes explicit error handling for missing files, missing
sheets, permission issues, empty datasets, and Excel parsing failures.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple

import openpyxl
import pandas as pd

from config.settings import DATASET_PATH, SHEET_NAMES


def _resolve_workbook_path(path: Optional[Path]) -> Path:
    workbook_path = Path(path) if path is not None else DATASET_PATH
    if not workbook_path.exists():
        raise FileNotFoundError(f"Excel workbook not found: {workbook_path}")
    if not workbook_path.is_file():
        raise IsADirectoryError(f"Expected a file path, got directory: {workbook_path}")
    return workbook_path


def get_workbook_sheets(path: Optional[Path] = None) -> Tuple[str, ...]:
    """Return the sheet names available in the Excel workbook (read-only)."""
    workbook_path = _resolve_workbook_path(path)
    try:
        wb = openpyxl.load_workbook(workbook_path, read_only=True, data_only=True)
    except PermissionError as exc:
        raise PermissionError(
            f"Permission denied reading workbook '{workbook_path}'. Close it in Excel and retry."
        ) from exc
    except Exception as exc:
        raise RuntimeError(
            f"Failed to read Excel workbook metadata from '{workbook_path}': {exc}"
        ) from exc

    try:
        return tuple(wb.sheetnames)
    finally:
        wb.close()


def describe_loaded_datasets(data: Dict[str, pd.DataFrame]) -> Dict[str, Dict[str, object]]:
    """Return concise row/column/dtype summaries for loaded DataFrames."""
    summary: Dict[str, Dict[str, object]] = {}
    for name, df in data.items():
        summary[name] = {
            "rows": int(df.shape[0]),
            "columns": int(df.shape[1]),
            "column_names": [str(c) for c in df.columns],
            "dtypes": {str(c): str(dt) for c, dt in df.dtypes.items()},
        }
    return summary


def load_sheet(
    sheet_name: str,
    path: Optional[Path] = None,
) -> pd.DataFrame:
    """Load a single sheet from the EduPro Excel workbook into a DataFrame."""
    workbook_path = _resolve_workbook_path(path)
    available = get_workbook_sheets(workbook_path)
    if sheet_name not in available:
        raise ValueError(
            f"Sheet '{sheet_name}' not found in {workbook_path}. "
            f"Available sheets: {list(available)}"
        )

    try:
        df = pd.read_excel(workbook_path, sheet_name=sheet_name, engine="openpyxl")
    except PermissionError as exc:
        raise PermissionError(
            f"Permission denied reading sheet '{sheet_name}' from '{workbook_path}'."
        ) from exc
    except Exception as exc:
        raise RuntimeError(
            f"Failed to parse sheet '{sheet_name}' from '{workbook_path}': {exc}"
        ) from exc

    if df.empty:
        raise ValueError(f"Loaded sheet '{sheet_name}' from '{workbook_path}' is empty.")
    return df


def load_all_sheets(
    path: Optional[Path] = None,
    expected_sheets: Tuple[str, ...] = SHEET_NAMES,
) -> Dict[str, pd.DataFrame]:
    """Load all expected EduPro sheets in a single read-only pass."""
    workbook_path = _resolve_workbook_path(path)
    available = get_workbook_sheets(workbook_path)
    missing = [name for name in expected_sheets if name not in available]
    if missing:
        raise ValueError(
            f"Workbook {workbook_path} is missing expected sheets: {missing}. "
            f"Found: {list(available)}"
        )

    try:
        loaded: Dict[str, pd.DataFrame] = pd.read_excel(
            workbook_path,
            sheet_name=list(expected_sheets),
            engine="openpyxl",
        )
    except PermissionError as exc:
        raise PermissionError(
            f"Permission denied reading workbook '{workbook_path}'. Close it in Excel and retry."
        ) from exc
    except Exception as exc:
        raise RuntimeError(
            f"Failed to load Excel sheets {list(expected_sheets)} from '{workbook_path}': {exc}"
        ) from exc

    result: Dict[str, pd.DataFrame] = {}
    for name in expected_sheets:
        df = loaded[name]
        if df.empty:
            raise ValueError(f"Sheet '{name}' in '{workbook_path}' contains 0 rows.")
        result[name] = df
    return result
