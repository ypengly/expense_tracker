"""Delete page: pick a record, confirm, delete."""
import streamlit as st

from .. import services
from ..validators import ValidationError
from .common import flash, safe_load, show_errors, show_flash


def render():
    st.title("Delete Expense")
    show_flash()
    expenses = safe_load(services.list_expenses)
    if expenses.empty:
        st.info("There is nothing to delete.")
        return

    labels = {r.expense_id: f"{r.expense_id} | {r.date:%Y-%m-%d} | {r.description} | ${r.amount:,.2f}"
              for r in expenses.itertuples()}
    selected = st.selectbox("Select an expense", list(labels), format_func=labels.get)
    st.warning(f"You are about to delete: **{labels[selected]}**")

    # Confirmation: the button stays disabled until the box is ticked
    confirmed = st.checkbox("Yes, I am sure I want to delete this record", key=f"confirm_{selected}")
    if st.button("Delete permanently", type="primary", disabled=not confirmed):
        try:
            services.delete_expense(selected)
            flash(f"{selected} deleted.")
            st.rerun()
        except ValidationError as exc:
            show_errors(exc.errors)
        except Exception as exc:
            st.error(f"Could not delete: {exc}")
