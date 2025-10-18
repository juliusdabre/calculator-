
# PropWealth Cashflow & Yield Calculator

A Streamlit app to estimate Australian property cashflow, rental yield, stamp duty (indicative), and 10-year projections.

## Features
- State selector with **indicative stamp duty** calculation (NSW, VIC, QLD, WA, SA, TAS, ACT, NT)
- Inputs for price, deposit, rate, loan term, rent, growth rates, vacancy, and expenses
- Auto **gross yield** and **Year-1 net cashflow**
- **10-year projection** for value, rent, and cashflow
- Charts and CSV/TXT downloads

> ⚠️ Stamp duty logic is **simplified** and for illustration only. Validate with an official calculator before advice/settlement.

## Run Locally
```bash
pip install -r requirements.txt
streamlit run propwealth_cashflow_calculator.py
```

## Deploy on Streamlit Cloud
1. Push these files to a GitHub repo.
2. On https://share.streamlit.io/ create a new app pointing to `propwealth_cashflow_calculator.py`.
3. Add `requirements.txt` in the same repo.
4. Click **Deploy**.

## Example Scenario
- Price: $600,000 (QLD), Deposit 20%, Rate 6% p.a., Term 30y
- Rent: $600/week, Rent Growth 3% p.a., Capital Growth 6% p.a., Vacancy 2%
- Variable Expenses: 20% of rent, Fixed Expenses: $1,500/yr

This typically shows:
- Gross Yield ~ 5.2%
- Positive Net Cashflow (Yr 1) depending on inputs
- Equity and value projections over 10 years
