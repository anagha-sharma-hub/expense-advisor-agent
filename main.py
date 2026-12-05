"""Run the Expense Advisor agent in the terminal."""
from pathlib import Path

from agent import ExpenseAdvisorAgent, categorise

DATA = Path(__file__).parent / "data" / "expenses.csv"


def main():
    budget = float(input("Enter your monthly budget in Rs (e.g. 6000): ") or 6000)
    agent = ExpenseAdvisorAgent(budget=budget, category_budgets={"Outings": 1000, "Snacks": 800})
    agent.load_csv(DATA)
    last_day = agent.expenses["date"].max()

    while True:
        print("\n1. Show report   2. Add an expense   3. Quit")
        choice = input("Choose: ").strip()
        if choice == "1":
            report = agent.analyse()
            print("\n" + agent.act(report))
        elif choice == "2":
            text = input("What did you spend on? (e.g. swiggy dinner): ")
            amount = float(input("Amount in Rs: "))
            category = categorise(text)
            print(f"Detected category: {category}")
            last_day = last_day + __import__("pandas").Timedelta(days=1)
            agent.add_expense(last_day, amount, text, category)
            print(f"Added for {last_day.date()}.")
        elif choice == "3":
            break


if __name__ == "__main__":
    main()
