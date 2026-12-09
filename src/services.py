"""Business logic + CRUD. Sits between the UI and the Excel data layer.

UI  ->  services (rules, validation)  ->  excel_db (file access)
"""
import pandas as pd

from . import config, excel_db
from .validators import ValidationError, validate_category, validate_expense

EXP = config.EXPENSES_SHEET
CAT = config.CATEGORIES_SHEET


# ----------------------------------------------------------------- categories
def list_categories(path=None) -> pd.DataFrame:
    return excel_db.read_sheet(CAT, path)


def add_category(name, budget, path=None) -> str:
    df = list_categories(path)
    clean = validate_category(name, budget, df["name"].tolist())
    new_id = excel_db.next_id(df, "category_id", "CAT")
    row = pd.DataFrame([{"category_id": new_id, **clean}])
    excel_db.write_sheet(CAT, pd.concat([df, row], ignore_index=True), path)
    return new_id


def delete_category(category_id, path=None) -> None:
    """Business rule: a category that still has expenses cannot be deleted."""
    cats = list_categories(path)
    match = cats[cats["category_id"] == category_id]
    if match.empty:
        raise ValidationError([f"Category {category_id} not found."])
    name = match.iloc[0]["name"]
    if (list_expenses(path)["category"] == name).any():
        raise ValidationError([f"'{name}' is used by existing expenses and cannot be deleted."])
    excel_db.write_sheet(CAT, cats[cats["category_id"] != category_id], path)


# ------------------------------------------------------------------- expenses
def list_expenses(path=None) -> pd.DataFrame:
    """READ: all expenses, newest first."""
    df = excel_db.read_sheet(EXP, path)
    return df.sort_values(["date", "expense_id"], ascending=False).reset_index(drop=True)


def get_expense(expense_id, path=None) -> dict:
    """READ one record as a dict (date converted to a python date)."""
    df = excel_db.read_sheet(EXP, path)
    match = df[df["expense_id"] == expense_id]
    if match.empty:
        raise ValidationError([f"Expense {expense_id} not found."])
    record = match.iloc[0].to_dict()
    record["date"] = pd.Timestamp(record["date"]).date()
    return record


def _is_duplicate(df: pd.DataFrame, clean: dict, ignore_id=None) -> bool:
    """Duplicate = same date + category + description (case-insensitive) + amount."""
    same = (
        (df["date"] == pd.Timestamp(clean["date"]))
        & (df["category"] == clean["category"])
        & (df["description"].fillna("").str.lower() == clean["description"].lower())
        & ((df["amount"] - clean["amount"]).abs() < 0.005)
    )
    if ignore_id:                       # when editing, a record must not clash with itself
        same &= df["expense_id"] != ignore_id
    return bool(same.any())


def add_expense(data: dict, path=None) -> str:
    """CREATE: validate -> check duplicate -> assign ID -> save."""
    categories = list_categories(path)["name"].tolist()
    clean = validate_expense(data, categories)
    df = excel_db.read_sheet(EXP, path)
    if _is_duplicate(df, clean):
        raise ValidationError(["An identical expense already exists (same date, category, description and amount)."])
    new_id = excel_db.next_id(df, "expense_id", "EXP")
    row = pd.DataFrame([{"expense_id": new_id, **clean}])
    excel_db.write_sheet(EXP, pd.concat([df, row], ignore_index=True), path)
    return new_id


def update_expense(expense_id, data: dict, path=None) -> None:
    """UPDATE: same checks as create, then overwrite the matching row."""
    categories = list_categories(path)["name"].tolist()
    clean = validate_expense(data, categories)
    df = excel_db.read_sheet(EXP, path)
    idx = df.index[df["expense_id"] == expense_id]
    if len(idx) == 0:
        raise ValidationError([f"Expense {expense_id} not found."])
    if _is_duplicate(df, clean, ignore_id=expense_id):
        raise ValidationError(["Another expense with identical details already exists."])
    for col, value in clean.items():
        df.loc[idx[0], col] = pd.Timestamp(value) if col == "date" else value
    excel_db.write_sheet(EXP, df, path)


def delete_expense(expense_id, path=None) -> None:
    """DELETE: remove the row. (The UI asks for confirmation BEFORE calling this.)"""
    df = excel_db.read_sheet(EXP, path)
    if expense_id not in df["expense_id"].values:
        raise ValidationError([f"Expense {expense_id} not found."])
    excel_db.write_sheet(EXP, df[df["expense_id"] != expense_id], path)


def filter_expenses(df, text="", categories=None, date_from=None, date_to=None) -> pd.DataFrame:
    """Search + filter an expenses DataFrame (works on data already loaded in memory)."""
    out = df
    if text and text.strip():
        t = text.strip().lower()
        out = out[out["description"].fillna("").str.lower().str.contains(t, regex=False)
                  | out["expense_id"].str.lower().str.contains(t, regex=False)]
    if categories:
        out = out[out["category"].isin(categories)]
    if date_from:
        out = out[out["date"] >= pd.Timestamp(date_from)]
    if date_to:
        out = out[out["date"] <= pd.Timestamp(date_to)]
    return out
