"""piggy_tools.py - user-defined module (Version 3): input, CSV storage and display helpers."""
import math

import pandas as pd

CATEGORIES = ("Food", "Travel", "Study", "Fun", "Other")
FIELDS = ["date", "amount", "category", "note"]


def get_positive_number(prompt):
    while True:
        try:
            number = float(input(prompt))
            if math.isfinite(number) and number > 0:
                return number
            print("  ! The value must be greater than zero.")
        except ValueError:
            print("  ! That is not a number. Try again.")


def get_category():
    while True:
        answer = input(f"Enter category {CATEGORIES}: ").strip().capitalize()
        if answer in CATEGORIES:
            return answer
        print("  ! Unknown category. Use one of:", ", ".join(CATEGORIES))


def load_csv(path):
    """Return a list of expense dictionaries; [] if the file is missing or empty."""
    try:
        frame = pd.read_csv(path)
    except FileNotFoundError:
        print("  (no saved file yet - fresh start)")
        return []
    except pd.errors.EmptyDataError:
        print("  (saved file is empty - fresh start)")
        return []
    rows = []
    for rec in frame.to_dict("records"):
        try:
            amt = float(rec["amount"])
            cat = str(rec["category"]).strip().capitalize()
            if amt > 0 and cat in CATEGORIES:
                note = rec["note"] if isinstance(rec["note"], str) else ""
                rows.append({"date": str(rec["date"]), "amount": amt, "category": cat, "note": note})
        except (KeyError, ValueError, TypeError):
            continue          # ignore damaged rows
    print(f"  (loaded {len(rows)} expense(s))")
    return rows


def save_csv(path, expenses):
    try:
        pd.DataFrame(expenses, columns=FIELDS).to_csv(path, index=False)
        print(f"  Saved {len(expenses)} expense(s) to {path}")
    except OSError as err:
        print("  Could not save:", err)


def clean(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def progress_bar(percent, width=20):
    filled = min(width, int(round(percent / 100 * width)))
    return "[" + "#" * filled + "-" * (width - filled) + f"] {percent:g}%"
