"""Dashboard page: key numbers, charts, budget alerts."""
from datetime import date

import streamlit as st

from .. import reports, services
from .common import safe_load, show_flash


def render():
    st.title("Dashboard")
    show_flash()
    expenses = safe_load(services.list_expenses)
    categories = safe_load(services.list_categories)

    if expenses.empty:
        st.info("No expenses yet. Add your first one on the 'Add Expense' page.")
        return

    this_month = date.today().strftime("%Y-%m")
    month_total = expenses[expenses["date"].dt.strftime("%Y-%m") == this_month]["amount"].sum()

    # --- summary statistics ---
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total records", len(expenses))
    c2.metric("Total spent", f"${expenses['amount'].sum():,.2f}")
    c3.metric(f"Spent in {this_month}", f"${month_total:,.2f}")
    c4.metric("Average expense", f"${expenses['amount'].mean():,.2f}")

    # --- budget alerts (business logic) ---
    status = reports.budget_status(expenses, categories, this_month)
    for _, row in status[status["status"] == "Over budget"].iterrows():
        st.error(f"{row['category']}: over budget by ${-row['remaining']:,.2f} this month.")
    for _, row in status[status["status"] == "Near limit"].iterrows():
        st.warning(f"{row['category']}: {row['used_pct']:.0f}% of this month's budget used.")

    # --- charts ---
    left, right = st.columns(2)
    with left:
        st.subheader("Spending by category")
        st.bar_chart(reports.category_summary(expenses).set_index("category")["total"])
    with right:
        st.subheader("Monthly trend")
        st.line_chart(reports.monthly_summary(expenses).set_index("month")["total"])

    st.subheader(f"Budget status - {this_month}")
    st.dataframe(status, hide_index=True)

    st.subheader("Latest 5 expenses")
    st.dataframe(expenses.head(5), hide_index=True)
