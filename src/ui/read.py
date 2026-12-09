"""Read page: searchable, filterable table + record details."""
import streamlit as st

from .. import services
from .common import date_range_picker, safe_load, show_flash


def render():
    st.title("Expenses")
    show_flash()
    expenses = safe_load(services.list_expenses)
    categories = safe_load(services.list_categories)["name"].tolist()

    # --- filters ---
    f1, f2, f3 = st.columns([2, 2, 2])
    text = f1.text_input("Search (description or ID)")
    chosen = f2.multiselect("Category", categories)
    with f3:
        date_from, date_to = date_range_picker(expenses, "Date range", key="read_dates")

    filtered = services.filter_expenses(expenses, text, chosen, date_from, date_to)
    st.caption(f"{len(filtered)} of {len(expenses)} records - total ${filtered['amount'].sum():,.2f}")
    st.dataframe(filtered, hide_index=True)

    # --- details of ONE record ---
    st.subheader("Record details")
    if filtered.empty:
        st.info("Nothing matches the current filters.")
        return
    selected = st.selectbox("Select an expense", filtered["expense_id"].tolist())
    record = services.get_expense(selected)
    d1, d2 = st.columns(2)
    d1.write(f"**ID:** {record['expense_id']}")
    d1.write(f"**Date:** {record['date']:%d %b %Y}")
    d1.write(f"**Category:** {record['category']}")
    d2.write(f"**Description:** {record['description']}")
    d2.write(f"**Amount:** ${record['amount']:,.2f}")
    d2.write(f"**Payment method:** {record['payment_method']}")
