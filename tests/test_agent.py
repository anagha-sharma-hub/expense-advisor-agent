from agent import ExpenseAdvisorAgent, categorise


def make_agent(daily, budget=3000, days=10):
    agent = ExpenseAdvisorAgent(budget=budget)
    for d in range(1, days + 1):
        agent.add_expense(f"2026-11-{d:02d}", daily, "lunch", "Food")
    return agent


def test_categorise():
    assert categorise("Swiggy dinner") == "Food"
    assert categorise("metro ticket") == "Travel"
    assert categorise("random thing") == "Other"


def test_on_track():
    assert make_agent(daily=50).analyse().status == "ON TRACK"


def test_over_budget():
    report = make_agent(daily=200).analyse()   # 200 x 30 = 6000 > 3000
    assert report.status == "OVER BUDGET"
    assert report.projected_total > 3000


def test_projection_is_linear():
    report = make_agent(daily=100).analyse()
    assert abs(report.projected_total - 3000) < 1
