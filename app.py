"""Entry point.  Start with:  streamlit run app.py"""
import streamlit as st

from src import excel_db
from src.ui import create, dashboard, delete, read, reports, update

st.set_page_config(page_title="Expense Tracker (Excel DB)", layout="wide")

try:
    excel_db.init_db()          # creates data/expenses.xlsx if it does not exist
except excel_db.DatabaseError as exc:
    st.error(str(exc))
    st.stop()

PAGES = {
    "Dashboard": dashboard.render,
    "Expenses (Read)": read.render,
    "Add Expense (Create)": create.render,
    "Edit Expense (Update)": update.render,
    "Delete Expense": delete.render,
    "Reports": reports.render,
}

st.sidebar.title("Expense Tracker")
choice = st.sidebar.radio("Go to", list(PAGES))
st.sidebar.caption("Database: data/expenses.xlsx")
PAGES[choice]()
