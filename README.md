# Smart Expense Advisor

🔗 **Live demo:** https://expense-advisor-agent-26viwfyj89xs2xndbapusn.streamlit.app/

Smart Expense Advisor is an AI agent web app that helps students stay within their monthly budget. The user logs daily expenses (free text such as "swiggy dinner" and an amount), and the agent detects the category, predicts the month-end spending with linear regression, and returns a colour-coded status (ON TRACK, WARNING or OVER BUDGET), the biggest spending category and clear advice. Unusual expenses are flagged automatically.

- Agent type: goal-based agent with learning (perceive, decide, act)
- Model: Linear regression on cumulative spending, plus keyword-based category detection
- Built with: Python, pandas, scikit-learn, Streamlit
- Deployed on: Streamlit Community Cloud

Course: BTAM531 Artificial Intelligence (CIA-3) | Author: Anagha Sharma

For educational purposes only. Not financial advice.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py      # web app
python main.py            # terminal version
python -m pytest          # tests
```
