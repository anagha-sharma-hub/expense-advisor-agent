"""
Smart Expense Advisor - a goal-based, learning agent.

Goal      : keep the student within their monthly budget.
Perceives : expense records (date, category, amount) + monthly budget.
Decides   : predicts month-end spending, finds the problem category,
            flags unusual expenses, chooses a status and advice.
Acts      : returns/prints an alert and concrete advice.
"""
import calendar
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

# Simple keyword map used to auto-categorise free-text entries such as "swiggy 250".
KEYWORDS = {
    "Food": ["swiggy", "zomato", "lunch", "dinner", "breakfast", "mess", "canteen", "meal"],
    "Travel": ["bus", "metro", "auto", "uber", "ola", "rapido", "cab", "petrol"],
    "Snacks": ["chai", "coffee", "snack", "biscuit", "juice", "chips", "tea"],
    "Subscriptions": ["netflix", "spotify", "prime", "hotstar", "youtube", "subscription"],
    "Stationery": ["pen", "notebook", "xerox", "print", "book", "stationery"],
    "Outings": ["movie", "mall", "trip", "party", "cafe", "outing"],
}


def categorise(description: str) -> str:
    """Guess a category from free text; fall back to 'Other'."""
    text = description.lower()
    for category, words in KEYWORDS.items():
        if any(word in text for word in words):
            return category
    return "Other"


@dataclass
class Report:
    as_of: str
    spent_so_far: float
    projected_total: float
    budget: float
    status: str
    top_category: str
    daily_allowance: float
    advice: list = field(default_factory=list)
    unusual: list = field(default_factory=list)
    category_spend: dict = field(default_factory=dict)


class ExpenseAdvisorAgent:
    WARNING_RATIO = 0.90  # warn when projected spend crosses 90% of budget

    def __init__(self, budget: float, category_budgets: dict | None = None):
        self.budget = float(budget)
        self.category_budgets = category_budgets or {}
        self.expenses = pd.DataFrame(columns=["date", "category", "amount", "description"])

    # ---------- PERCEIVE ----------
    def load_csv(self, path: str) -> None:
        self.expenses = pd.read_csv(path, parse_dates=["date"])

    def add_expense(self, date, amount: float, description: str, category: str | None = None) -> None:
        category = category or categorise(description)
        row = {"date": pd.Timestamp(date), "category": category,
               "amount": float(amount), "description": description}
        self.expenses = pd.concat([self.expenses, pd.DataFrame([row])], ignore_index=True)
        self.expenses["date"] = pd.to_datetime(self.expenses["date"])

    def _month_view(self, as_of: pd.Timestamp) -> pd.DataFrame:
        df = self.expenses
        mask = (df["date"].dt.year == as_of.year) & (df["date"].dt.month == as_of.month) & (df["date"] <= as_of)
        return df[mask]

    # ---------- DECIDE ----------
    def predict_month_end(self, as_of: pd.Timestamp) -> float:
        """Learn the trend of cumulative spending and extend it to the last day of the month."""
        month = self._month_view(as_of)
        days_in_month = calendar.monthrange(as_of.year, as_of.month)[1]
        daily = month.groupby(month["date"].dt.day)["amount"].sum()
        daily = daily.reindex(range(1, as_of.day + 1), fill_value=0.0)
        cumulative = daily.cumsum()

        if len(cumulative) < 3:  # not enough data to learn a trend
            return float(cumulative.iloc[-1] / as_of.day * days_in_month)

        X = np.arange(1, len(cumulative) + 1).reshape(-1, 1)
        model = LinearRegression().fit(X, cumulative.values)
        projected = float(model.predict([[days_in_month]])[0])
        return max(projected, float(cumulative.iloc[-1]))

    def find_unusual(self, as_of: pd.Timestamp) -> list:
        """Flag expenses much larger than normal for their category (mean + 2 std)."""
        flagged = []
        month = self._month_view(as_of)
        for category, group in self.expenses.groupby("category"):
            if len(group) < 5:
                continue
            limit = group["amount"].mean() + 2 * group["amount"].std()
            for _, row in month[month["category"] == category].iterrows():
                if row["amount"] > limit:
                    flagged.append(f"{row['date'].date()} {row['description']} "
                                   f"(Rs {row['amount']:.0f}) is unusually high for {category}")
        return flagged

    def analyse(self, as_of=None) -> Report:
        as_of = pd.Timestamp(as_of) if as_of is not None else self.expenses["date"].max()
        month = self._month_view(as_of)
        days_in_month = calendar.monthrange(as_of.year, as_of.month)[1]
        days_left = days_in_month - as_of.day

        spent = float(month["amount"].sum())
        projected = self.predict_month_end(as_of)
        category_spend = month.groupby("category")["amount"].sum().sort_values(ascending=False).to_dict()
        top_category = next(iter(category_spend), "None")

        # Status decision
        if projected > self.budget:
            status = "OVER BUDGET"
        elif projected > self.WARNING_RATIO * self.budget:
            status = "WARNING"
        else:
            status = "ON TRACK"

        remaining = self.budget - spent
        daily_allowance = remaining / days_left if days_left > 0 else 0.0

        report = Report(as_of=str(as_of.date()), spent_so_far=spent, projected_total=projected,
                        budget=self.budget, status=status, top_category=top_category,
                        daily_allowance=max(daily_allowance, 0.0), category_spend=category_spend,
                        unusual=self.find_unusual(as_of))
        report.advice = self._advice(report, days_left, as_of.day)
        return report

    def _advice(self, r: Report, days_left: int, day: int) -> list:
        advice = []
        current_daily = r.spent_so_far / day
        if r.status == "ON TRACK":
            advice.append("You are on track. Keep it up!")
        else:
            overshoot = r.projected_total - r.budget
            if overshoot > 0:
                advice.append(f"At this pace you will reach Rs {r.projected_total:.0f}, "
                              f"Rs {overshoot:.0f} over your Rs {r.budget:.0f} budget.")
            else:
                advice.append(f"You are projected to use {r.projected_total / r.budget:.0%} of your budget. Be careful.")
            if r.spent_so_far >= r.budget:
                advice.append("You have already used your whole budget. Avoid all non-essential spending.")
            elif days_left > 0:
                advice.append(f"Try to keep spending under Rs {r.daily_allowance:.0f} per day "
                              f"(you currently spend about Rs {current_daily:.0f} per day).")
            top_amount = r.category_spend.get(r.top_category, 0)
            share = top_amount / r.spent_so_far if r.spent_so_far else 0
            advice.append(f"{r.top_category} is your biggest category ({share:.0%} of spending). "
                          f"Trimming it is the quickest way to recover.")
        for category, limit in self.category_budgets.items():
            spent = r.category_spend.get(category, 0)
            if spent > limit:
                advice.append(f"{category} has already crossed its Rs {limit:.0f} limit (spent Rs {spent:.0f}).")
        return advice

    # ---------- ACT ----------
    def act(self, report: Report) -> str:
        lines = [
            f"=== Expense Advisor Report (as of {report.as_of}) ===",
            f"Status           : {report.status}",
            f"Budget           : Rs {report.budget:.0f}",
            f"Spent so far     : Rs {report.spent_so_far:.0f}",
            f"Projected total  : Rs {report.projected_total:.0f}",
            "",
            "Spending by category:",
        ]
        lines += [f"  - {c}: Rs {a:.0f}" for c, a in report.category_spend.items()]
        lines += ["", "Advice:"] + [f"  * {a}" for a in report.advice]
        if report.unusual:
            lines += ["", "Unusual expenses:"] + [f"  ! {u}" for u in report.unusual]
        return "\n".join(lines)
