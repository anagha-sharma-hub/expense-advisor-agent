"""Web interface for the Smart Expense Advisor agent (Streamlit)."""
import calendar
from pathlib import Path

import pandas as pd
import streamlit as st

from agent import ExpenseAdvisorAgent, categorise

DATA = Path(__file__).parent / "data" / "expenses.csv"

st.set_page_config(page_title="Smart Expense Advisor", page_icon="💰")
st.title("💰 Smart Expense Advisor")
st.caption("An AI agent that watches your spending, predicts month-end totals and gives advice. "
           "CIA-3, BTAM531 Artificial Intelligence")

# ---------- Sidebar: agent settings ----------
st.sidebar.header("Settings")
budget = st.sidebar.number_input("Monthly budget (Rs)", min_value=500, value=6000, step=500)
outings_limit = st.sidebar.number_input("Outings limit (Rs)", min_value=0, value=1000, step=100)
snacks_limit = st.sidebar.number_input("Snacks limit (Rs)", min_value=0, value=800, step=100)

# ---------- Perceive: load data (kept in session so added expenses persist) ----------
if "expenses" not in st.session_state:
    st.session_state.expenses = pd.read_csv(DATA, parse_dates=["date"])

agent = ExpenseAdvisorAgent(budget, {"Outings": outings_limit, "Snacks": snacks_limit})
agent.expenses = st.session_state.expenses.copy()

# ---------- Add a new expense ----------
st.subheader("Add an expense")
last_day = agent.expenses["date"].max()
with st.form("add_expense", clear_on_submit=True):
    col1, col2, col3 = st.columns([3, 1, 2])
    text = col1.text_input("What did you spend on?", placeholder="e.g. swiggy dinner")
    amount = col2.number_input("Amount (Rs)", min_value=1, value=100)
    day = col3.date_input("Date", value=(last_day + pd.Timedelta(days=1)).date())
    submitted = st.form_submit_button("Add expense")
if submitted and text.strip():
    category = categorise(text)
    agent.add_expense(day, amount, text, category)
    st.session_state.expenses = agent.expenses
    st.success(f"Added Rs {amount} for '{text}'. The agent detected the category: **{category}**")

# ---------- Decide ----------
report = agent.analyse()

st.subheader("Agent report")
colour = {"ON TRACK": "green", "WARNING": "orange", "OVER BUDGET": "red"}[report.status]
st.markdown(f"### Status: :{colour}[{report.status}]")
m1, m2, m3 = st.columns(3)
m1.metric("Spent so far", f"Rs {report.spent_so_far:.0f}")
m2.metric("Projected month-end", f"Rs {report.projected_total:.0f}")
m3.metric("Budget", f"Rs {report.budget:.0f}")

# ---------- Charts ----------
month = agent._month_view(pd.Timestamp(report.as_of))
days_in_month = calendar.monthrange(pd.Timestamp(report.as_of).year, pd.Timestamp(report.as_of).month)[1]
daily = month.groupby(month["date"].dt.day)["amount"].sum().reindex(range(1, days_in_month + 1), fill_value=0)
cumulative = daily.cumsum()
cumulative[cumulative.index > pd.Timestamp(report.as_of).day] = None
chart = pd.DataFrame({"Spent so far": cumulative, "Budget": float(budget)})
st.write("**Cumulative spending vs budget**")
st.line_chart(chart)

st.write("**Spending by category**")
st.bar_chart(pd.Series(report.category_spend, name="Rs"))

# ---------- Act ----------
st.subheader("Advice")
for line in report.advice:
    st.write(f"- {line}")
if report.unusual:
    st.subheader("Unusual expenses")
    for line in report.unusual:
        st.warning(line)

with st.expander("Show all expenses"):
    st.dataframe(agent.expenses.sort_values("date", ascending=False), width="stretch")
