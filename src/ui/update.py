"""Update page: pick a record, edit it, save back to Excel."""
import streamlit as st

from .. import services
from ..validators import ValidationError
from .common import expense_fields, flash, safe_load, show_errors, show_flash


def render():
    st.title("Edit Expense")
    show_flash()
    expenses = safe_load(services.list_expenses)
    categories = safe_load(services.list_categories)["name"].tolist()
    if expenses.empty:
        st.info("There is nothing to edit yet.")
        return

    labels = {r.expense_id: f"{r.expense_id} | {r.date:%Y-%m-%d} | {r.description} | ${r.amount:,.2f}"
              for r in expenses.itertuples()}
    selected = st.selectbox("Select an expense", list(labels), format_func=labels.get)
    current = services.get_expense(selected)

    # Using the ID in the widget keys resets the form whenever another record is selected
    with st.form(f"update_{selected}"):
        data = expense_fields(categories, defaults=current, key_prefix=f"{selected}_")
        submitted = st.form_submit_button("Save changes")
    if submitted:
        try:
            services.update_expense(selected, data)
            flash(f"{selected} updated.")
            st.rerun()
        except ValidationError as exc:
            show_errors(exc.errors)
        except Exception as exc:
            st.error(f"Could not save: {exc}")
