"""Reporting helpers: pure functions that turn expense DataFrames into summaries."""
from io import BytesIO

import pandas as pd

from . import config


def category_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Total / count / average per category, with each category's share of the total."""
    if df.empty:
        return pd.DataFrame(columns=["category", "total", "count", "average", "share_pct"])
    out = (df.groupby("category")["amount"]
             .agg(total="sum", count="count", average="mean")
             .reset_index().sort_values("total", ascending=False))
    out["share_pct"] = (out["total"] / out["total"].sum() * 100).round(1)
    return out.round(2).reset_index(drop=True)


def monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["month", "total", "count"])
    tmp = df.dropna(subset=["date"]).assign(month=lambda d: d["date"].dt.strftime("%Y-%m"))
    return (tmp.groupby("month")["amount"].agg(total="sum", count="count")
               .reset_index().sort_values("month").round(2))


def budget_status(expenses: pd.DataFrame, categories: pd.DataFrame, month: str) -> pd.DataFrame:
    """Compare one month's spending with each category's monthly budget.

    month format: "YYYY-MM".  Business rule: >=80% used -> warning, >100% -> over budget.
    """
    if expenses.empty:
        spent = pd.Series(dtype=float)
    else:
        in_month = expenses[expenses["date"].dt.strftime("%Y-%m") == month]
        spent = in_month.groupby("category")["amount"].sum()

    out = categories[["name", "monthly_budget"]].rename(columns={"name": "category", "monthly_budget": "budget"})
    out["spent"] = out["category"].map(spent).fillna(0.0).round(2)
    out["remaining"] = (out["budget"] - out["spent"]).round(2)
    out["used_pct"] = (out["spent"] / out["budget"].where(out["budget"] > 0) * 100).fillna(0).round(1)

    def label(row):
        if row["budget"] > 0 and row["spent"] > row["budget"]:
            return "Over budget"
        if row["budget"] > 0 and row["spent"] >= row["budget"] * config.BUDGET_WARNING_RATIO:
            return "Near limit"
        return "OK"

    out["status"] = out.apply(label, axis=1) if len(out) else pd.Series(dtype=str)
    return out


def export_to_excel(sheets: dict) -> bytes:
    """Build an in-memory .xlsx from {sheet_name: DataFrame} for st.download_button."""
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for name, df in sheets.items():
            df = df.copy()
            if "date" in df.columns:
                df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
            df.to_excel(writer, sheet_name=name[:31], index=False)   # Excel sheet names max 31 chars
    return buffer.getvalue()
