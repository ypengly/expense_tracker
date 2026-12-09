"""Create the sample database with dummy data.  Run:  python -m src.seed"""
import random
from datetime import date, timedelta

import pandas as pd

from . import config, excel_db

SAMPLES = {
    "Food": ["Lunch at market", "Groceries", "Coffee", "Dinner with friends", "Street food"],
    "Transport": ["Tuk-tuk ride", "Fuel", "Monthly bus pass", "Ride-hailing"],
    "Utilities": ["Electricity bill", "Water bill", "Internet", "Phone top-up"],
    "Entertainment": ["Cinema", "Streaming subscription", "Concert ticket", "Game purchase"],
    "Health": ["Pharmacy", "Clinic visit", "Vitamins"],
    "Education": ["Online course", "Textbook", "Stationery"],
}
RANGES = {"Food": (2, 25), "Transport": (2, 40), "Utilities": (10, 60),
          "Entertainment": (5, 40), "Health": (5, 50), "Education": (8, 70)}


def build_sample_expenses(n=50, seed=42) -> pd.DataFrame:
    rng = random.Random(seed)                  # fixed seed -> same data every time
    start = date(2026, 9, 1)
    rows, seen = [], set()
    while len(rows) < n:
        cat = rng.choice(list(SAMPLES))
        d = start + timedelta(days=rng.randint(0, 95))
        desc = rng.choice(SAMPLES[cat])
        amt = round(rng.uniform(*RANGES[cat]), 2)
        key = (d, cat, desc, amt)
        if key in seen:
            continue
        seen.add(key)
        rows.append({"expense_id": f"EXP-{len(rows) + 1:04d}", "date": d, "category": cat,
                     "description": desc, "amount": amt,
                     "payment_method": rng.choice(config.PAYMENT_METHODS)})
    return pd.DataFrame(rows, columns=config.EXPENSE_COLUMNS)


def seed(path=None, overwrite=True) -> None:
    path = excel_db._resolve(path)
    if overwrite:
        path.unlink(missing_ok=True)
    excel_db.init_db(path)                     # creates file + default categories
    excel_db.write_sheet(config.EXPENSES_SHEET, build_sample_expenses(), path)


if __name__ == "__main__":
    seed()
    print(f"Sample database created at {config.DB_PATH}")
