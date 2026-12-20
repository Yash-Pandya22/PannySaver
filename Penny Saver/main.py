"""Save the Penny - Personal Expense Tracker (Version 3: ASCII Piggy + progress bar + category report)."""
from datetime import datetime

import matplotlib.pyplot as plt
import pandas as pd

import piggy_tools as tools

CSV_PATH = "expenses.csv"

FACES = {
    "Happy":   ("(^ o ^)", "Great going!"),
    "Okay":    ("(- o -)", "Keep an eye on it."),
    "Worried": ("(O o O)", "Slow down!"),
    "Broke":   ("(x . x)", "Piggy is empty!"),
}


class Piggy:
    """Virtual pet whose mood follows how much of the budget is used."""

    def __init__(self, budget):
        self.budget = budget
        self.expenses = []

    def spent(self):
        return sum(e["amount"] for e in self.expenses)

    def left(self):
        return self.budget - self.spent()

    def used_percent(self):
        return self.spent() / self.budget * 100

    def mood(self):
        used = self.used_percent()
        if used < 50:
            return "Happy"
        elif used < 80:
            return "Okay"
        elif used <= 100:
            return "Worried"
        return "Broke"

    def badges(self):
        count = len(self.expenses)
        result = []
        if count >= 1:
            result.append("First Step")
        if count >= 10:
            result.append("Record Keeper")
        if count >= 10 and self.used_percent() < 80:
            result.append("Smart Saver")
        return result

    def add_expense(self):
        amount = tools.get_positive_number("Enter amount: ")
        category = tools.get_category()
        note = input("Enter note: ").strip()
        stamp = datetime.now().strftime("%Y-%m-%d")
        self.expenses.append({"date": stamp, "amount": amount, "category": category, "note": note})
        print("Expense added.")

    def list_expenses(self):
        if not self.expenses:
            print("No expenses recorded yet.")
            return
        table = pd.DataFrame(self.expenses)
        table["amount"] = table["amount"].map(tools.clean)
        table.index = range(1, len(table) + 1)
        print(table.to_string())

    def show_summary(self):
        print("Total spent :", tools.clean(self.spent()))
        print("Money left  :", tools.clean(self.left()))
        print(f"Budget used : {self.used_percent():g}%")
        print("Progress    :", tools.progress_bar(self.used_percent()))
        if self.expenses:
            report = pd.DataFrame(self.expenses).groupby("category")["amount"].agg(["count", "sum"])
            print("\nCategory report")
            for cat, row in report.iterrows():
                print(f"  {cat:<7} {int(row['count'])} item(s)  total {tools.clean(row['sum'])}")

    def show_mood(self):
        mood = self.mood()
        face, message = FACES[mood]
        print(f"   {face}")
        print(f"Piggy is {mood}: {message}")

    def show_badges(self):
        earned = self.badges()
        print("Badges:", ", ".join(earned) if earned else "none yet")

    def draw_pie(self):
        if not self.expenses:
            print("Nothing to draw yet. Add an expense first.")
            return
        totals = pd.DataFrame(self.expenses).groupby("category")["amount"].sum()
        colours = ["#f6b26b", "#6fa8dc", "#93c47d", "#e06666", "#b4a7d6"]
        plt.figure(figsize=(6, 6))
        plt.pie(totals, labels=totals.index, autopct="%1.1f%%", colors=colours[:len(totals)],
                explode=[0.04] * len(totals), shadow=True)
        plt.title(f"Spending by category - {datetime.now():%B %Y}")
        plt.savefig("pie_chart.png")
        print("Chart saved as pie_chart.png")
        plt.show()


MENU = """
===== SAVE THE PIGGY =====
1. Add expense
2. Show expenses
3. Summary
4. Piggy's mood
5. My badges
6. Pie chart
0. Save and exit"""


def main():
    print("Welcome! Keep Piggy happy until the month ends.")
    piggy = Piggy(tools.get_positive_number("Enter monthly budget: "))
    piggy.expenses = tools.load_csv(CSV_PATH)

    while True:
        print(MENU)
        choice = input("Enter your choice: ").strip()
        if choice == "1":
            piggy.add_expense()
        elif choice == "2":
            piggy.list_expenses()
        elif choice == "3":
            piggy.show_summary()
        elif choice == "4":
            piggy.show_mood()
        elif choice == "5":
            piggy.show_badges()
        elif choice == "6":
            piggy.draw_pie()
        elif choice == "0":
            tools.save_csv(CSV_PATH, piggy.expenses)
            print("Goodbye!")
            break
        else:
            print("Invalid choice, try 0 to 6.")


if __name__ == "__main__":
    main()
