"""Data-access layer: the ONLY module that touches the .xlsx file.

Think of it as a tiny database driver. Everything else calls
read_sheet() / write_sheet() and never opens the file itself.

Strategy ("load-modify-save"):
  1. Read every worksheet into pandas DataFrames.
  2. Change the DataFrame in memory.
  3. Write ALL sheets to a temporary file, then atomically swap it in.
Step 3 means a crash mid-write cannot leave a half-written, corrupt database.
"""
import os
import zipfile
from pathlib import Path

import pandas as pd

from . import config


class DatabaseError(Exception):
    """Raised for any problem reading/writing the Excel file (user-friendly text)."""


# Table name -> its columns. Used to create / repair the file.
SCHEMA = {
    config.EXPENSES_SHEET: config.EXPENSE_COLUMNS,
    config.CATEGORIES_SHEET: config.CATEGORY_COLUMNS,
}


def _resolve(path) -> Path:
    """Use the default database path unless a different one is given (tests do this)."""
    return Path(path) if path else config.DB_PATH


def _empty_sheets() -> dict:
    return {name: pd.DataFrame(columns=cols) for name, cols in SCHEMA.items()}


def _save_all(sheets: dict, path: Path) -> None:
    """Write all sheets to a temp file, then replace the real file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.stem + ".tmp.xlsx")
    try:
        with pd.ExcelWriter(tmp, engine="openpyxl") as writer:
            for name, df in sheets.items():
                df.to_excel(writer, sheet_name=name, index=False)
        os.replace(tmp, path)            # atomic swap
    except PermissionError as exc:       # typical on Windows if Excel has the file open
        raise DatabaseError(
            f"Cannot save '{path.name}'. Is it open in Excel? Close it and try again."
        ) from exc
    except OSError as exc:
        raise DatabaseError(f"Could not write '{path.name}': {exc}") from exc
    finally:
        tmp.unlink(missing_ok=True)      # clean up if something failed


def init_db(path=None) -> Path:
    """Create the Excel file (with headers + default categories) if it is missing."""
    path = _resolve(path)
    if not path.exists():
        sheets = _empty_sheets()
        sheets[config.CATEGORIES_SHEET] = pd.DataFrame(
            [(f"CAT-{i:04d}", name, budget)
             for i, (name, budget) in enumerate(config.DEFAULT_CATEGORIES, start=1)],
            columns=config.CATEGORY_COLUMNS,
        )
        _save_all(sheets, path)
    return path


def _load_all(path: Path) -> dict:
    """Read every sheet; repair missing sheets/columns so the app never crashes on them."""
    try:
        sheets = pd.read_excel(path, sheet_name=None, engine="openpyxl")
    except PermissionError as exc:
        raise DatabaseError(f"'{path.name}' is locked. Close it in Excel.") from exc
    except (zipfile.BadZipFile, ValueError, KeyError) as exc:
        raise DatabaseError(f"'{path.name}' is not a valid .xlsx file.") from exc
    except OSError as exc:
        raise DatabaseError(f"Could not read '{path.name}': {exc}") from exc

    for name, columns in SCHEMA.items():
        df = sheets.get(name)
        if df is None:                                   # sheet deleted by hand
            df = pd.DataFrame(columns=columns)
        for col in columns:                              # column deleted by hand
            if col not in df.columns:
                df[col] = pd.NA
        sheets[name] = df[columns]                       # enforce column order
    return sheets


def _clean_types(df: pd.DataFrame) -> pd.DataFrame:
    """Convert raw Excel cells into proper types; invalid values become NaT/0 (no crash)."""
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ("amount", "monthly_budget"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0).astype(float)  # always float, even if all values look like ints
    # Rows without an ID are junk (e.g. blank rows typed by hand) -> ignore
    id_col = df.columns[0]
    return df.dropna(subset=[id_col]).reset_index(drop=True)


def read_sheet(sheet: str, path=None) -> pd.DataFrame:
    """SELECT * FROM sheet"""
    path = init_db(path)
    return _clean_types(_load_all(path)[sheet].copy())


def write_sheet(sheet: str, df: pd.DataFrame, path=None) -> None:
    """Replace one table with `df`, keeping the other sheets untouched."""
    path = init_db(path)
    sheets = _load_all(path)
    df = df.copy()
    if "date" in df.columns:                             # store as a plain date, not date+time
        df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
    sheets[sheet] = df[SCHEMA[sheet]]
    _save_all(sheets, path)


def next_id(df: pd.DataFrame, id_col: str, prefix: str) -> str:
    """Generate a unique ID such as EXP-0043 (highest existing number + 1)."""
    numbers = df[id_col].astype(str).str.extract(r"(\d+)$")[0].dropna().astype(int)
    return f"{prefix}-{(numbers.max() if len(numbers) else 0) + 1:04d}"
