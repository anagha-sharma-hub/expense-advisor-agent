"""Creates a realistic month of sample student expenses (fake data) in data/expenses.csv."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

# category: (typical amount, chance it happens on a given day, example descriptions)
PATTERNS = {
    "Food": (150, 0.95, ["mess lunch", "swiggy dinner", "canteen breakfast"]),
    "Travel": (60, 0.85, ["bus fare", "metro", "auto to college"]),
    "Snacks": (50, 0.60, ["chai", "chips and juice", "coffee"]),
    "Stationery": (80, 0.10, ["notebook", "xerox", "pens"]),
    "Outings": (300, 0.06, ["movie", "cafe with friends", "mall trip"]),
}

start = date(2026, 11, 1)
rows = []
for i in range(20):  # 20 days of data, 1-20 Nov 2026
    d = start + timedelta(days=i)
    for category, (typical, chance, names) in PATTERNS.items():
        if random.random() < chance:
            amount = round(random.gauss(typical, typical * 0.25))
            rows.append([d.isoformat(), category, max(amount, 10), random.choice(names)])

rows.append(["2026-11-01", "Subscriptions", 199, "spotify"])
rows.append(["2026-11-14", "Outings", 1500, "friends birthday party"])  # an unusual expense

out = Path(__file__).parent / "expenses.csv"
with open(out, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["date", "category", "amount", "description"])
    writer.writerows(sorted(rows))
print(f"Wrote {len(rows)} rows to {out}")
