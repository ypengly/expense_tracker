"""CRUD + validation tests.  Run from the project root:  python -m unittest -v

Each test gets its own throw-away Excel file, so the real database is never touched.
"""
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from src import excel_db, reports, services
from src.validators import ValidationError


def sample(**overrides):
    data = {"date": date(2026, 11, 1), "category": "Food", "description": "Lunch",
            "amount": 5.50, "payment_method": "Cash"}
    data.update(overrides)
    return data


class BaseTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "test.xlsx"

    def tearDown(self):
        self._tmp.cleanup()


class TestDatabaseFile(BaseTest):
    def test_file_is_created_automatically(self):
        self.assertFalse(self.path.exists())
        excel_db.init_db(self.path)
        self.assertTrue(self.path.exists())

    def test_default_categories_exist(self):
        self.assertGreaterEqual(len(services.list_categories(self.path)), 1)

    def test_empty_database_reads_as_empty_table(self):
        self.assertEqual(len(services.list_expenses(self.path)), 0)

    def test_corrupt_file_gives_friendly_error(self):
        self.path.write_text("this is not an xlsx file")
        with self.assertRaises(excel_db.DatabaseError):
            services.list_expenses(self.path)


class TestCreate(BaseTest):
    def test_add_returns_id_and_persists(self):
        new_id = services.add_expense(sample(), self.path)
        self.assertEqual(new_id, "EXP-0001")
        # Re-read from disk: proves the data was really saved to Excel
        self.assertEqual(len(services.list_expenses(self.path)), 1)

    def test_ids_are_unique_and_increment(self):
        a = services.add_expense(sample(description="A"), self.path)
        b = services.add_expense(sample(description="B"), self.path)
        self.assertNotEqual(a, b)
        self.assertEqual(b, "EXP-0002")

    def test_required_fields(self):
        with self.assertRaises(ValidationError) as ctx:
            services.add_expense(sample(description="   ", date=None), self.path)
        self.assertEqual(len(ctx.exception.errors), 2)      # both problems reported

    def test_invalid_amounts(self):
        for bad in (0, -5, "abc", None, 10_000_000):
            with self.assertRaises(ValidationError, msg=f"amount={bad!r}"):
                services.add_expense(sample(amount=bad), self.path)

    def test_future_date_rejected(self):
        with self.assertRaises(ValidationError):
            services.add_expense(sample(date=date.today() + timedelta(days=1)), self.path)

    def test_unknown_category_rejected(self):
        with self.assertRaises(ValidationError):
            services.add_expense(sample(category="Nonexistent"), self.path)

    def test_duplicate_rejected_case_insensitive(self):
        services.add_expense(sample(description="Lunch"), self.path)
        with self.assertRaises(ValidationError):
            services.add_expense(sample(description="  lunch "), self.path)
        self.assertEqual(len(services.list_expenses(self.path)), 1)

    def test_duplicate_category_rejected(self):
        with self.assertRaises(ValidationError):
            services.add_category("food", 10, self.path)


class TestRead(BaseTest):
    def setUp(self):
        super().setUp()
        services.add_expense(sample(description="Coffee", amount=2), self.path)
        services.add_expense(sample(date=date(2026, 10, 5), category="Transport",
                                    description="Fuel", amount=20), self.path)

    def test_get_expense(self):
        rec = services.get_expense("EXP-0001", self.path)
        self.assertEqual(rec["description"], "Coffee")
        self.assertEqual(rec["date"], date(2026, 11, 1))

    def test_get_missing_expense(self):
        with self.assertRaises(ValidationError):
            services.get_expense("EXP-9999", self.path)

    def test_search_text(self):
        df = services.list_expenses(self.path)
        self.assertEqual(len(services.filter_expenses(df, text="cof")), 1)

    def test_filter_category_and_dates(self):
        df = services.list_expenses(self.path)
        self.assertEqual(len(services.filter_expenses(df, categories=["Transport"])), 1)
        self.assertEqual(len(services.filter_expenses(df, date_from=date(2026, 11, 1))), 1)
        self.assertEqual(len(services.filter_expenses(df, date_to=date(2026, 10, 31))), 1)


class TestUpdate(BaseTest):
    def setUp(self):
        super().setUp()
        services.add_expense(sample(description="Coffee", amount=2), self.path)
        services.add_expense(sample(description="Tea", amount=3), self.path)

    def test_update_saves_changes(self):
        services.update_expense("EXP-0001", sample(description="Latte", amount=4.25), self.path)
        rec = services.get_expense("EXP-0001", self.path)
        self.assertEqual((rec["description"], rec["amount"]), ("Latte", 4.25))

    def test_update_does_not_touch_other_rows(self):
        services.update_expense("EXP-0001", sample(description="Latte", amount=4), self.path)
        self.assertEqual(services.get_expense("EXP-0002", self.path)["description"], "Tea")

    def test_update_can_keep_same_values(self):
        # saving a record without changes must not count as a duplicate of itself
        services.update_expense("EXP-0001", sample(description="Coffee", amount=2), self.path)

    def test_update_into_duplicate_rejected(self):
        with self.assertRaises(ValidationError):
            services.update_expense("EXP-0001", sample(description="Tea", amount=3), self.path)

    def test_update_validates(self):
        with self.assertRaises(ValidationError):
            services.update_expense("EXP-0001", sample(amount=-1), self.path)

    def test_update_missing_record(self):
        with self.assertRaises(ValidationError):
            services.update_expense("EXP-9999", sample(), self.path)


class TestDelete(BaseTest):
    def test_delete_removes_record(self):
        services.add_expense(sample(description="A"), self.path)
        services.add_expense(sample(description="B"), self.path)
        services.delete_expense("EXP-0001", self.path)
        remaining = services.list_expenses(self.path)
        self.assertEqual(remaining["expense_id"].tolist(), ["EXP-0002"])

    def test_delete_missing_record(self):
        with self.assertRaises(ValidationError):
            services.delete_expense("EXP-9999", self.path)

    def test_ids_not_reused_blindly(self):
        services.add_expense(sample(description="A"), self.path)
        services.add_expense(sample(description="B"), self.path)
        services.delete_expense("EXP-0001", self.path)
        self.assertEqual(services.add_expense(sample(description="C"), self.path), "EXP-0003")

    def test_cannot_delete_category_in_use(self):
        services.add_expense(sample(), self.path)
        cat_id = services.list_categories(self.path).query("name == 'Food'")["category_id"].iloc[0]
        with self.assertRaises(ValidationError):
            services.delete_category(cat_id, self.path)

    def test_can_delete_unused_category(self):
        cid = services.add_category("Gifts", 50, self.path)
        services.delete_category(cid, self.path)
        self.assertNotIn("Gifts", services.list_categories(self.path)["name"].tolist())


class TestReports(BaseTest):
    def setUp(self):
        super().setUp()
        services.add_expense(sample(description="A", amount=100), self.path)
        services.add_expense(sample(category="Transport", description="B", amount=50), self.path)

    def test_category_summary(self):
        summary = reports.category_summary(services.list_expenses(self.path))
        self.assertEqual(summary.iloc[0]["category"], "Food")
        self.assertAlmostEqual(summary["share_pct"].sum(), 100, delta=0.2)

    def test_budget_status_over_limit(self):
        # Transport budget is 100 by default; add 60 more -> 110 spent
        services.add_expense(sample(category="Transport", description="C", amount=60), self.path)
        status = reports.budget_status(services.list_expenses(self.path),
                                       services.list_categories(self.path), "2026-11")
        row = status[status["category"] == "Transport"].iloc[0]
        self.assertEqual(row["status"], "Over budget")

    def test_export_produces_valid_excel(self):
        data = reports.export_to_excel({"Expenses": services.list_expenses(self.path)})
        import io
        back = pd.read_excel(io.BytesIO(data), sheet_name="Expenses")
        self.assertEqual(len(back), 2)


if __name__ == "__main__":
    unittest.main()
