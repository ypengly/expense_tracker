# Expense Tracker - Excel as a Database

A beginner-to-intermediate case study: a small Streamlit app whose **database is a single
Excel file** (`data/expenses.xlsx`). It demonstrates CRUD, validation, business rules and reporting.

**Stack:** Python 3.9+, Streamlit (UI), Pandas + OpenPyXL (read/write Excel).

## Features
| Page | What it does |
|---|---|
| Dashboard | Total records, total spent, this-month spend, average; budget alerts; category bar chart, monthly line chart, latest expenses |
| Expenses (Read) | Table with text search, category and date filters; "Record details" view |
| Add Expense (Create) | Validated form; blocks duplicates; second tab adds categories |
| Edit Expense (Update) | Pick a record, edit it, save back to Excel |
| Delete Expense | Pick a record, tick a confirmation box, then delete |
| Reports | Filter by date and category; summaries by category / month / payment method; **download as Excel** |

## Project structure
```
expense_tracker/
├── app.py                 # Streamlit entry point + sidebar navigation
├── requirements.txt
├── README.md
├── data/
│   └── expenses.xlsx      # the "database" (auto-created if missing)
├── src/
│   ├── config.py          # file path, sheet names, columns, constants
│   ├── excel_db.py        # ONLY module that touches the file (data-access layer)
│   ├── validators.py      # input validation (pure functions)
│   ├── services.py        # CRUD + business rules (duplicates, category-in-use)
│   ├── reports.py         # summaries, budget status, Excel export
│   ├── seed.py            # creates the sample data
│   └── ui/                # one module per page + shared helpers (common.py)
└── tests/
    └── test_crud.py       # 30 unit tests (unittest)
```
Layering: `UI -> services -> excel_db -> .xlsx`. Each layer only talks to the one below it.

## Installation
```bash
cd expense_tracker
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m src.seed                # optional: (re)create the sample data
streamlit run app.py              # opens http://localhost:8501
```
If `data/expenses.xlsx` is deleted, the app recreates an empty one (with default categories) on startup.

## How Excel is used as a database
| Database concept | Excel equivalent here |
|---|---|
| Database | `data/expenses.xlsx` |
| Table | A worksheet (`Expenses`, `Categories`) |
| Column | Header cell in row 1 |
| Row / record | One row |
| Primary key | `expense_id` (`EXP-0001`) / `category_id` (`CAT-0001`) = highest number + 1 |
| Foreign key | `Expenses.category` holds a `Categories.name` (checked in code) |
| Query (WHERE) | Pandas filtering on a DataFrame |
| INSERT / UPDATE / DELETE | Change the DataFrame, then save |

**Load-modify-save:** each operation reads all sheets into DataFrames, changes them in memory, writes
every sheet to a temporary file, then swaps it over the real file (`os.replace`). A crash mid-save cannot
corrupt the database. Open/locked files and corrupt files raise a friendly `DatabaseError`.

**Missing/invalid data:** unreadable dates become empty, non-numeric amounts become 0, rows without an ID are
ignored, and deleted sheets/columns are recreated, so a hand-edited file will not crash the app.

**Business rules:** amount > 0; no future dates; category must exist; no duplicate expense (same date +
category + description + amount); a category with expenses cannot be deleted; budget alert at 80% / over 100%.

### Limitations (why this is not production architecture)
- Whole file is rewritten on every change - fine for thousands of rows, slow for millions.
- No concurrent users: two people saving at once can overwrite each other (last write wins).
- No transactions, indexes, or enforced foreign keys.
- Excel must be closed on Windows while the app saves.
Great for learning, prototypes, and single-user tools; use SQLite/PostgreSQL when you outgrow it.

## Tests
```bash
python -m unittest -v        # or: pytest
```
Tests use a temporary Excel file, never your real data. Coverage: file creation and corrupt-file handling;
**Create** (ID generation, required fields, invalid amounts, future date, unknown category, duplicates);
**Read** (get one, missing ID, search, category/date filters); **Update** (saves, other rows untouched,
no self-duplicate, validation); **Delete** (removes row, missing ID, IDs not reused, category-in-use rule);
**Reports** (summary, over-budget status, Excel export).

## Application screens (description)
1. **Dashboard** - four metric cards, red/yellow budget banners, two charts side by side, budget table.
2. **Expenses** - three filter inputs above a sortable table; caption shows "N of M records - total $X".
3. **Add Expense** - two-column form; every validation message is shown at once.
4. **Edit / Delete** - dropdown of records ("EXP-0007 | 2026-11-03 | Coffee | $2.50"); delete button stays disabled until confirmed.
5. **Reports** - filters, summary tables, charts and a "Download report as Excel" button.

## Ideas to extend
Edit categories; recurring expenses; CSV import; user login; replace `excel_db.py` with a SQLite version
(the rest of the code would not change - that is the point of the layered design).
