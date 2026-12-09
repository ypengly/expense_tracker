"""Small Streamlit helpers shared by every page."""
from datetime import date

import streamlit as st

from .. import config, excel_db


def safe_load(func, *args, **kwargs):
    """Call a data function; on a file problem show a friendly error and stop the page."""
    try:
        return func(*args, **kwargs)
    except excel_db.DatabaseError as exc:
        st.error(f"Database problem: {exc}")
        st.stop()


def flash(message: str) -> None:
    """Remember a success message so it survives st.rerun() and is shown on the next run."""
    st.session_state["flash"] = message


def show_flash() -> None:
    message = st.session_state.pop("flash", None)
    if message:
        st.success(message)


def show_errors(errors) -> None:
    for error in errors:
        st.error(error)


def date_range_picker(df, label="Date range", key=None):
    """Date-range input that defaults to the first/last date in the data."""
    if df.empty or df["date"].isna().all():
        lo = hi = date.today()
    else:
        lo, hi = df["date"].min().date(), df["date"].max().date()
    picked = st.date_input(label, value=(lo, hi), key=key)
    # While the user is still choosing, Streamlit returns only ONE date
    if isinstance(picked, (list, tuple)) and len(picked) == 2:
        return picked[0], picked[1]
    return lo, hi


def expense_fields(categories: list, defaults=None, key_prefix="") -> dict:
    """Draw the expense input widgets (used by BOTH Create and Update) and return their values."""
    d = defaults or {}
    col1, col2 = st.columns(2)
    with col1:
        the_date = st.date_input("Date", value=d.get("date", date.today()), key=f"{key_prefix}date")
        category = st.selectbox(
            "Category", categories,
            index=categories.index(d["category"]) if d.get("category") in categories else 0,
            key=f"{key_prefix}category")
        methods = config.PAYMENT_METHODS
        payment = st.selectbox(
            "Payment method", methods,
            index=methods.index(d["payment_method"]) if d.get("payment_method") in methods else 0,
            key=f"{key_prefix}payment")
    with col2:
        description = st.text_input("Description", value=d.get("description", ""),
                                    max_chars=config.MAX_DESCRIPTION_LENGTH, key=f"{key_prefix}desc")
        amount = st.number_input("Amount ($)", min_value=0.0, value=float(d.get("amount", 0.0)),
                                 step=0.5, format="%.2f", key=f"{key_prefix}amount")
    return {"date": the_date, "category": category, "description": description,
            "amount": amount, "payment_method": payment}
