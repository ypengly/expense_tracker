"""Input validation. Pure functions - no Excel, no Streamlit - so they are easy to test."""
from datetime import date, datetime

from . import config


class ValidationError(Exception):
    """Holds a LIST of messages so the form can show every problem at once."""

    def __init__(self, errors):
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


def validate_expense(data: dict, valid_categories: list) -> dict:
    """Check an expense and return a cleaned copy (trimmed text, rounded amount)."""
    errors = []

    # --- date ---
    the_date = data.get("date")
    if isinstance(the_date, datetime):
        the_date = the_date.date()
    if not isinstance(the_date, date):
        errors.append("Date is required.")
    elif the_date > date.today():
        errors.append("Date cannot be in the future.")

    # --- category ---
    category = data.get("category")
    if not category:
        errors.append("Category is required.")
    elif category not in valid_categories:
        errors.append(f"Unknown category '{category}'.")

    # --- description ---
    description = (data.get("description") or "").strip()
    if not description:
        errors.append("Description is required.")
    elif len(description) > config.MAX_DESCRIPTION_LENGTH:
        errors.append(f"Description must be at most {config.MAX_DESCRIPTION_LENGTH} characters.")

    # --- amount ---
    amount = data.get("amount")
    try:
        amount = round(float(amount), 2)
        if amount <= 0:
            errors.append("Amount must be greater than 0.")
        elif amount > config.MAX_AMOUNT:
            errors.append(f"Amount cannot exceed {config.MAX_AMOUNT:,}.")
    except (TypeError, ValueError):
        errors.append("Amount must be a number.")

    # --- payment method ---
    payment = data.get("payment_method")
    if payment not in config.PAYMENT_METHODS:
        errors.append("Please choose a valid payment method.")

    if errors:
        raise ValidationError(errors)
    return {"date": the_date, "category": category, "description": description,
            "amount": amount, "payment_method": payment}


def validate_category(name, budget, existing_names: list) -> dict:
    errors = []
    name = (name or "").strip()
    if not name:
        errors.append("Category name is required.")
    elif name.lower() in [n.lower() for n in existing_names]:
        errors.append(f"Category '{name}' already exists.")   # duplicate prevention
    try:
        budget = round(float(budget), 2)
        if budget < 0:
            errors.append("Budget cannot be negative.")
    except (TypeError, ValueError):
        errors.append("Budget must be a number.")
    if errors:
        raise ValidationError(errors)
    return {"name": name, "monthly_budget": budget}
