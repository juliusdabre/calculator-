
import streamlit as st
import pandas as pd
import numpy as np
import math
import io
import matplotlib.pyplot as plt

st.set_page_config(page_title="PropWealth Cashflow & Yield Calculator", page_icon="📈", layout="wide")

st.title("📈 PropWealth Cashflow & Yield Calculator")
st.caption("Investor-ready: rental yield, stamp duty estimate, cashflow, and 10-year projections. *Stamp duty logic is simplified and indicative.*")

# -----------------------------
# Utility functions
# -----------------------------
def au_stamp_duty(state: str, price: float, first_home: bool=False, investor: bool=True):
    \"\"\"Rough, simplified stamp duty estimator for Australian states (2025 indicative).
    NOTE: These brackets are simplified and should be verified before advice. 
    Returns duty (AUD). Excludes foreign buyer surcharges and some concessions.
    \"\"\"
    s = state.upper()
    p = price

    # Basic brackets (approximate, simplified)
    # Source: indicative patterns; *do not use for legal/settlement calculations.*
    if s == "NSW":
        # Progressive: 1.25% > 14k then 1.5% to 32k then 3.5% to 87k then 4.5% to 327k then 5.5% to 1.089m then 7%
        duty = 0.0
        if p <= 14600:
            duty = 0.0
        elif p <= 30500:
            duty = (p - 14600) * 0.0125
        elif p <= 81000:
            duty = (30500 - 14600) * 0.0125 + (p - 30500) * 0.015
        elif p <= 313000:
            duty = (30500 - 14600) * 0.0125 + (81000 - 30500) * 0.015 + (p - 81000) * 0.035
        elif p <= 1055000:
            duty = (30500 - 14600) * 0.0125 + (81000 - 30500) * 0.015 + (313000 - 81000) * 0.035 + (p - 313000) * 0.045
        else:
            duty = (30500 - 14600) * 0.0125 + (81000 - 30500) * 0.015 + (313000 - 81000) * 0.035 + (1055000 - 313000) * 0.045 + (p - 1055000) * 0.07
        return max(duty, 0.0)
    elif s == "VIC":
        # Simple approx: 1.4% up to 25k, 2.4% 25-130k, 6% 130-960k, 5.5% >960k (rounded simplification)
        if p <= 25000:
            return p * 0.014
        elif p <= 130000:
            return 25000 * 0.014 + (p - 25000) * 0.024
        elif p <= 960000:
            return 25000 * 0.014 + (130000 - 25000) * 0.024 + (p - 130000) * 0.06
        else:
            return 25000 * 0.014 + (130000 - 25000) * 0.024 + (960000 - 130000) * 0.06 + (p - 960000) * 0.055
    elif s == "QLD":
        # Investment schedule approx (owner-occupier slightly different)
        if p <= 5000:
            return 0.0
        elif p <= 75000:
            return (p - 5000) * 0.015
        elif p <= 540000:
            return (75000 - 5000) * 0.015 + (p - 75000) * 0.035
        elif p <= 1000000:
            return (75000 - 5000) * 0.015 + (540000 - 75000) * 0.035 + (p - 540000) * 0.045
        else:
            return (75000 - 5000) * 0.015 + (540000 - 75000) * 0.035 + (1000000 - 540000) * 0.045 + (p - 1000000) * 0.0475
    elif s == "WA":
        # Approx tiers
        if p <= 120000:
            return p * 0.0125
        elif p <= 150000:
            return 120000 * 0.0125 + (p - 120000) * 0.0225
        elif p <= 360000:
            return 120000 * 0.0125 + (150000 - 120000) * 0.0225 + (p - 150000) * 0.03
        elif p <= 725000:
            return 120000 * 0.0125 + (150000 - 120000) * 0.0225 + (360000 - 150000) * 0.03 + (p - 360000) * 0.0375
        else:
            return 120000 * 0.0125 + (150000 - 120000) * 0.0225 + (360000 - 150000) * 0.03 + (725000 - 360000) * 0.0375 + (p - 725000) * 0.0475
    elif s == "SA":
        # Approx tiers
        if p <= 12500:
            return 0.0
        elif p <= 30000:
            return (p - 12500) * 0.01
        elif p <= 50000:
            return (30000 - 12500) * 0.01 + (p - 30000) * 0.02
        elif p <= 100000:
            return (30000 - 12500) * 0.01 + (50000 - 30000) * 0.02 + (p - 50000) * 0.03
        elif p <= 200000:
            return (30000 - 12500) * 0.01 + (50000 - 30000) * 0.02 + (100000 - 50000) * 0.03 + (p - 100000) * 0.035
        else:
            return (30000 - 12500) * 0.01 + (50000 - 30000) * 0.02 + (100000 - 50000) * 0.03 + (200000 - 100000) * 0.035 + (p - 200000) * 0.045
    elif s == "TAS":
        if p <= 3000:
            return 50.0
        elif p <= 25000:
            return 50 + (p - 3000) * 0.0175
        elif p <= 87500:
            return 50 + (25000 - 3000) * 0.0175 + (p - 25000) * 0.021
        elif p <= 200000:
            return 50 + (25000 - 3000) * 0.0175 + (87500 - 25000) * 0.021 + (p - 87500) * 0.031
        elif p <= 375000:
            return 50 + (25000 - 3000) * 0.0175 + (87500 - 25000) * 0.021 + (200000 - 87500) * 0.031 + (p - 200000) * 0.041
        else:
            return 50 + (25000 - 3000) * 0.0175 + (87500 - 25000) * 0.021 + (200000 - 87500) * 0.031 + (375000 - 200000) * 0.041 + (p - 375000) * 0.0415
    elif s == "ACT":
        # Highly simplified flat approx 4% for modeling
        return p * 0.04
    elif s == "NT":
        # Simplified: 4.95% flat approx (actual is tiered)
        return p * 0.0495
    else:
        return 0.0

def monthly_repayment_pni(principal, annual_rate, years):
    \"\"\"P&I monthly repayment.\"\"\"
    if annual_rate <= 0 or years <= 0:
        return principal / (years * 12) if years > 0 else 0.0
    r = annual_rate / 12.0
    n = years * 12
    return principal * (r * (1 + r)**n) / ((1 + r)**n - 1)

def project_10_years(
    price, deposit_pct, rate, years, 
    weekly_rent, rent_growth, capital_growth, 
    expense_pct, extra_expenses, vacancy_pct
):
    deposit_amt = price * deposit_pct / 100.0
    loan = price - deposit_amt
    m_repay = monthly_repayment_pni(loan, rate/100.0, years)
    annual_debt_service = m_repay * 12

    rows = []
    value = price
    annual_rent = weekly_rent * 52
    for yr in range(0, 11):
        # Value and rent progression (year 0 is current)
        if yr > 0:
            value *= (1 + capital_growth/100.0)
            annual_rent *= (1 + rent_growth/100.0)

        # Vacancy and expenses
        effective_rent = annual_rent * (1 - vacancy_pct/100.0)
        variable_expenses = effective_rent * (expense_pct/100.0)
        total_expenses = variable_expenses + extra_expenses

        net_income_before_debt = effective_rent - total_expenses
        net_cashflow = net_income_before_debt - annual_debt_service

        rows.append({
            "Year": yr,
            "Property Value": round(value, 2),
            "Gross Rent (annual)": round(annual_rent, 2),
            "Effective Rent (after vacancy)": round(effective_rent, 2),
            "Expenses (variable %)": round(variable_expenses, 2),
            "Expenses (fixed $)": round(extra_expenses, 2),
            "Total Expenses": round(total_expenses, 2),
            "Debt Service (annual)": round(annual_debt_service, 2),
            "Net Cashflow": round(net_cashflow, 2),
        })

    df = pd.DataFrame(rows)
    return df, loan, deposit_amt, annual_debt_service

# -----------------------------
# Inputs
# -----------------------------
colA, colB, colC = st.columns([1.1, 1.1, 1])
with colA:
    state = st.selectbox("State", ["NSW","VIC","QLD","WA","SA","TAS","ACT","NT"], index=2)
    price = st.number_input("Purchase Price (A$)", min_value=50000.0, value=600000.0, step=10000.0, format="%.2f")
    deposit_pct = st.slider("Deposit (%)", min_value=0.0, max_value=40.0, value=20.0, step=1.0)
    loan_years = st.slider("Loan Term (years)", 5, 35, 30, 1)
    interest_rate = st.number_input("Interest Rate p.a. (%)", min_value=1.0, max_value=15.0, value=6.0, step=0.1, format="%.2f")

with colB:
    weekly_rent = st.number_input("Weekly Rent (A$)", min_value=100.0, value=600.0, step=10.0, format="%.2f")
    rent_growth = st.slider("Rent Growth p.a. (%)", 0.0, 10.0, 3.0, 0.5)
    capital_growth = st.slider("Capital Growth p.a. (%)", 0.0, 12.0, 6.0, 0.5)
    vacancy_pct = st.slider("Vacancy Allowance (%)", 0.0, 10.0, 2.0, 0.5)

with colC:
    expense_pct = st.slider("Variable Expenses (% of rent)  \n(e.g., PM fees + rates + ins + maint.)", 0.0, 40.0, 20.0, 1.0)
    fixed_expenses = st.number_input("Fixed Expenses ($/yr)  \n(e.g., strata, body corp, land tax)", min_value=0.0, value=1500.0, step=100.0, format="%.2f")
    fhb = st.checkbox("First Home Buyer?", value=False)
    investor = st.checkbox("Investor (no concessions)?", value=True)

# Stamp duty estimate
duty = au_stamp_duty(state, price, first_home=fhb, investor=investor)

# Projections
df, loan, deposit_amt, annual_debt_service = project_10_years(
    price=price,
    deposit_pct=deposit_pct,
    rate=interest_rate,
    years=loan_years,
    weekly_rent=weekly_rent,
    rent_growth=rent_growth,
    capital_growth=capital_growth,
    expense_pct=expense_pct,
    extra_expenses=fixed_expenses,
    vacancy_pct=vacancy_pct
)

# -----------------------------
# Metrics
# -----------------------------
col1, col2, col3, col4 = st.columns(4)
gross_rent_yr1 = weekly_rent * 52
gross_yield = (gross_rent_yr1 / price) * 100.0
net_cf_yr1 = df.loc[df['Year'] == 0, 'Net Cashflow'].values[0]
equity_yr10 = df.loc[df['Year'] == 10, 'Property Value'].values[0] - loan  # simple: no principal reduction breakdown shown separately

with col1:
    st.metric("Stamp Duty (est.)", f"A${duty:,.0f}")
with col2:
    st.metric("Gross Rental Yield (Year 1)", f"{gross_yield:.2f}%")
with col3:
    st.metric("Net Cashflow (Year 1)", f"A${net_cf_yr1:,.0f} /yr")
with col4:
    st.metric("Equity (Year 10, est.)", f"A${equity_yr10:,.0f}")

st.markdown("---")

# -----------------------------
# Tables
# -----------------------------
st.subheader("10-Year Projection Table")
st.dataframe(df.style.format({
    "Property Value": "A${:,.0f}",
    "Gross Rent (annual)": "A${:,.0f}",
    "Effective Rent (after vacancy)": "A${:,.0f}",
    "Expenses (variable %)": "A${:,.0f}",
    "Expenses (fixed $)": "A${:,.0f}",
    "Total Expenses": "A${:,.0f}",
    "Debt Service (annual)": "A${:,.0f}",
    "Net Cashflow": "A${:,.0f}",
}))

# -----------------------------
# Charts
# -----------------------------
st.subheader("Projection Charts")

# Property value over time
fig1, ax1 = plt.subplots()
ax1.plot(df["Year"], df["Property Value"])
ax1.set_xlabel("Year")
ax1.set_ylabel("Property Value (A$)")
ax1.set_title("Projected Property Value (10 Years)")
st.pyplot(fig1)

# Rent vs Net Cashflow
fig2, ax2 = plt.subplots()
ax2.plot(df["Year"], df["Gross Rent (annual)"], label="Gross Rent (annual)")
ax2.plot(df["Year"], df["Net Cashflow"], label="Net Cashflow (annual)")
ax2.set_xlabel("Year")
ax2.set_ylabel("A$ per year")
ax2.set_title("Rent & Net Cashflow Over Time")
ax2.legend()
st.pyplot(fig2)

# -----------------------------
# Downloadables
# -----------------------------
st.subheader("Downloads")
csv = df.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download Projection as CSV", data=csv, file_name="propwealth_projection.csv", mime="text/csv")

# Summary export
summary_text = f\"\"\"PropWealth Cashflow Summary ({state})

Purchase Price: A${price:,.0f}
Deposit: {deposit_pct:.1f}% (A${deposit_amt:,.0f})
Loan: A${loan:,.0f}
Interest Rate: {interest_rate:.2f}% p.a. | Term: {loan_years} years

Weekly Rent: A${weekly_rent:,.0f}
Gross Yield (Yr 1): {gross_yield:.2f}%
Vacancy Allowance: {vacancy_pct:.1f}%
Variable Expenses: {expense_pct:.1f}% of rent
Fixed Expenses: A${fixed_expenses:,.0f}/yr

Stamp Duty (est.): A${duty:,.0f}

Net Cashflow (Yr 1): A${net_cf_yr1:,.0f}/yr
Projected Property Value (Yr 10): A${df.loc[df['Year']==10,'Property Value'].values[0]:,.0f}
Projected Equity (Yr 10): A${equity_yr10:,.0f}

*Stamp duty schedule simplified; validate before settlement.*
\"\"\"
st.download_button("⬇️ Download Summary (TXT)", data=summary_text, file_name="propwealth_cashflow_summary.txt", mime="text/plain")

st.markdown(\"\"\"
---
**Notes & Assumptions**
- Stamp duty brackets are **simplified** and for **illustration only**. Confirm figures with an official calculator before advice or contracts.
- Debt service assumes **P&I** over the chosen term; for interest-only, set term high and interpret cashflow accordingly.
- Net cashflow excludes tax effects (depreciation, negative gearing), transaction costs, and property-specific items (strata sinking fund, special levies, etc.).
- Equity shown as `value - initial loan` (does not include principal reduction schedule).
\"\"\")
