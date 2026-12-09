"""Create page: add an expense (and, in a second tab, a category)."""
import streamlit as st

from .. import services
from ..validators import ValidationError
from .common import expense_fields, safe_load, show_errors, show_flash


def render():
    st.title("Add Expense")
    show_flash()
    tab_expense, tab_category = st.tabs(["New expense", "New category"])

    with tab_expense:
        categories = safe_load(services.list_categories)["name"].tolist()
        if not categories:
            st.warning("Create a category first (next tab).")
        else:
            # clear_on_submit empties the form after a successful save
            with st.form("create_expense", clear_on_submit=True):
                data = expense_fields(categories, key_prefix="new_")
                submitted = st.form_submit_button("Save expense")
            if submitted:
                try:
                    new_id = services.add_expense(data)
                    st.success(f"Saved as {new_id}.")
                except ValidationError as exc:
                    show_errors(exc.errors)
                except Exception as exc:          # file errors etc.
                    st.error(f"Could not save: {exc}")

    with tab_category:
        with st.form("create_category", clear_on_submit=True):
            name = st.text_input("Category name")
            budget = st.number_input("Monthly budget ($)", min_value=0.0, step=10.0, value=100.0)
            if st.form_submit_button("Save category"):
                try:
                    st.success(f"Saved as {services.add_category(name, budget)}.")
                except ValidationError as exc:
                    show_errors(exc.errors)
                except Exception as exc:
                    st.error(f"Could not save: {exc}")
