"""Phase 2 project environment and configuration verification entrypoint.

Usage (Windows 11 / PowerShell):
    python run.py
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import List, Tuple

import openpyxl

from config.settings import (
    AGE_GROUPS,
    APP_SUBTITLE,
    APP_TITLE,
    APP_VERSION,
    BASE_DIR,
    DATASET_PATH,
    SHEET_NAMES,
    ensure_directories,
    get_managed_directories,
)

REQUIRED_PACKAGES: Tuple[str, ...] = (
    "pandas",
    "numpy",
    "plotly",
    "matplotlib",
    "seaborn",
    "scipy",
    "statsmodels",
    "streamlit",
    "openpyxl",
)

PROJECT_MODULES: Tuple[str, ...] = (
    "config.settings",
    "src.data_loader",
    "src.data_validation",
    "src.data_cleaning",
    "src.data_integration",
    "src.demographic_analysis",
    "src.enrollment_analysis",
    "src.behavioral_analysis",
    "src.teacher_analysis",
    "src.transaction_analysis",
    "src.statistical_analysis",
    "src.report_generator",
    "dashboard.app",
)


def check_dependencies() -> List[Tuple[str, bool, str]]:
    """Verify required third-party packages can be imported."""
    results: List[Tuple[str, bool, str]] = []
    for pkg in REQUIRED_PACKAGES:
        try:
            mod = importlib.import_module(pkg)
            version = getattr(mod, "__version__", "unknown")
            results.append((pkg, True, version))
        except Exception as exc:  # pragma: no cover - diagnostic output
            results.append((pkg, False, str(exc)))
    return results


def check_project_imports() -> List[Tuple[str, bool, str]]:
    """Verify internal project modules can be imported cleanly."""
    results: List[Tuple[str, bool, str]] = []
    for mod_name in PROJECT_MODULES:
        try:
            importlib.import_module(mod_name)
            results.append((mod_name, True, "ok"))
        except Exception as exc:  # pragma: no cover - diagnostic output
            results.append((mod_name, False, str(exc)))
    return results


def check_directories() -> List[Tuple[str, bool, Path]]:
    """Verify managed project directories exist."""
    ensure_directories()
    results: List[Tuple[str, bool, Path]] = []
    for name, path in get_managed_directories().items():
        results.append((name, path.is_dir(), path))
    return results


def check_dataset() -> Tuple[bool, str]:
    """Verify the original Excel workbook exists and exposes expected sheets."""
    if not DATASET_PATH.is_file():
        return False, f"Dataset file not found: {DATASET_PATH}"

    wb = openpyxl.load_workbook(DATASET_PATH, read_only=True, data_only=True)
    try:
        actual_sheets = tuple(wb.sheetnames)
    finally:
        wb.close()

    missing = [s for s in SHEET_NAMES if s not in actual_sheets]
    if missing:
        return False, f"Missing expected sheets: {missing} (found {actual_sheets})"

    size_bytes = DATASET_PATH.stat().st_size
    return True, f"Accessible ({size_bytes:,} bytes) | sheets={list(actual_sheets)}"


def main() -> int:
    """Run all Phase 2 environment and architecture validation checks."""
    print(f"=== {APP_TITLE} v{APP_VERSION} ===")
    print(f"{APP_SUBTITLE}")
    print(f"Python: {sys.version.split()[0]} | Root: {BASE_DIR}\n")

    all_ok = True

    print("[1/4] Dependencies:")
    for pkg, ok, info in check_dependencies():
        status = "OK" if ok else "FAIL"
        all_ok = all_ok and ok
        print(f"  [{status}] {pkg}: {info}")

    print("\n[2/4] Project Imports:")
    for mod, ok, info in check_project_imports():
        status = "OK" if ok else "FAIL"
        all_ok = all_ok and ok
        print(f"  [{status}] {mod}: {info}")

    print("\n[3/4] Directories:")
    for name, ok, path in check_directories():
        status = "OK" if ok else "FAIL"
        all_ok = all_ok and ok
        rel = path.relative_to(BASE_DIR)
        print(f"  [{status}] {name}: {rel}")

    print("\n[4/4] Dataset & Config:")
    ds_ok, ds_info = check_dataset()
    all_ok = all_ok and ds_ok
    print(f"  [{'OK' if ds_ok else 'FAIL'}] {DATASET_PATH.relative_to(BASE_DIR)}: {ds_info}")
    print(f"  [OK] Configured age groups: {len(AGE_GROUPS)} bands")

    print(f"\nOverall Status: {'PASS' if all_ok else 'FAIL'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
