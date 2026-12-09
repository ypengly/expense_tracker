"""Central configuration: file location, sheet names and column layouts.

Keeping these in ONE place means the rest of the code never hard-codes
"magic strings" - if you rename a column you change it here only.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "expenses.xlsx"          # our "database"

# One worksheet == one table
EXPENSES_SHEET = "Expenses"
CATEGORIES_SHEET = "Categories"

EXPENSE_COLUMNS = ["expense_id", "date", "category", "description", "amount", "payment_method"]
CATEGORY_COLUMNS = ["category_id", "name", "monthly_budget"]

# Allowed values / business-rule constants
PAYMENT_METHODS = ["Cash", "Card", "Bank Transfer", "Mobile Wallet"]
MAX_AMOUNT = 1_000_000
MAX_DESCRIPTION_LENGTH = 100
BUDGET_WARNING_RATIO = 0.80      # warn when 80% of a category budget is used

DEFAULT_CATEGORIES = [           # created automatically with a brand-new file
    ("Food", 300), ("Transport", 100), ("Utilities", 150),
    ("Entertainment", 80), ("Health", 100), ("Education", 120),
]
