# Smart Expense Advisor - AI Agent

**Course:** BTAM531 - Artificial Intelligence | **Assessment:** CIA-3
**Author:** Anagha Sharma

A software-based intelligent agent that helps a student stay within their monthly budget.
It watches expenses, predicts month-end spending, and gives advice before the student overspends.

## Problem
Students often run out of money before the month ends because they do not notice
where the money is going. This agent monitors spending and warns early.

## Agent design (PEAS)
| Element | Description |
|---|---|
| Performance measure | Student ends the month within budget; accurate predictions and useful advice |
| Environment | Student's daily expenses (date, category, amount) and a monthly budget |
| Actuators | Report, status alert (ON TRACK / WARNING / OVER BUDGET) and advice messages |
| Sensors | Expense records from a CSV file or typed in by the user |

**Agent type:** Goal-based agent with learning (goal = stay within budget; it learns the spending trend from past data).

## How it works (perceive - decide - act)
1. **Perceive:** loads expenses, auto-categorises free text (e.g. "swiggy dinner" -> Food).
2. **Decide:**
   - Linear regression on cumulative spending predicts the month-end total.
   - Compares the prediction with the budget to choose a status.
   - Finds the biggest spending category and a safe daily allowance.
   - Flags unusual expenses (amount > mean + 2 standard deviations for that category).
3. **Act:** prints a report with status, category breakdown, advice and warnings.

## Project structure
```
expense-advisor-agent/
  agent/expense_agent.py        # the agent (perceive, decide, act)
  data/generate_sample_data.py  # creates sample expenses
  data/expenses.csv             # sample data (fake)
  tests/test_agent.py           # unit tests
  docs/                         # project report and screenshots/
  main.py                       # terminal app
  app.py                        # web app (Streamlit)
  requirements.txt
```

## Live demo
Live app: _add your Streamlit link here_

## How to run
```bash
pip install -r requirements.txt
python data/generate_sample_data.py   # optional: regenerate sample data
python main.py                        # run the agent in the terminal
streamlit run app.py                  # run the web interface
python -m pytest                      # run tests
```

## Sample output
See `docs/screenshots/`.

## Limitations and future work
- Linear prediction is simple; seasonal models could do better.
- Categorisation uses keywords; a text classifier could handle more phrases.
- Add a web interface (Streamlit) and real bank/UPI data import.
