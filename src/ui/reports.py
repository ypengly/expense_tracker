"""Reports page: filter by date/category, view summaries, export to Excel."""
from datetime import datetime

import streamlit as st

from .. import reports, services
from .common import date_range_picker, safe_load, show_flash


def render():
    st.title("Reports")
    show_flash()
    expenses = safe_load(services.list_expenses)
    categories = safe_load(services.list_categories)
    if expenses.empty:
        st.info("No data to report on yet.")
        return

    f1, f2 = st.columns(2)
    with f1:
        date_from, date_to = date_range_picker(expenses, "Date range", key="report_dates")
    chosen = f2.multiselect("Category (empty = all)", categories["name"].tolist())

    data = services.filter_expenses(expenses, categories=chosen, date_from=date_from, date_to=date_to)
    if data.empty:
        st.warning("No expenses match these filters.")
        return

    by_category = reports.category_summary(data)
    by_month = reports.monthly_summary(data)

    c1, c2, c3 = st.columns(3)
    c1.metric("Records", len(data))
    c2.metric("Total", f"${data['amount'].sum():,.2f}")
    c3.metric("Largest expense", f"${data['amount'].max():,.2f}")

    st.subheader("By category")
    st.dataframe(by_category, hide_index=True)
    st.subheader("By month")
    st.dataframe(by_month, hide_index=True)
    st.bar_chart(by_month.set_index("month")["total"])

    st.subheader("By payment method")
    st.bar_chart(data.groupby("payment_method")["amount"].sum())

    # --- export: build the file in memory and offer it as a download ---
    excel_bytes = reports.export_to_excel(
        {"Details": data, "By category": by_category, "By month": by_month})
    st.download_button(
        "Download report as Excel", data=excel_bytes,
        file_name=f"expense_report_{datetime.now():%Y%m%d_%H%M}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
