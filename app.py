import streamlit as st

# -------------------------------------------------
# Page Config
# -------------------------------------------------
st.set_page_config(page_title="Financial Risk Analyzer", layout="centered")

st.title("📊 Financial Risk Analyzer")
st.write("Combined **Beneish M-Score** and **Altman Z-Score** Analysis")

st.divider()

# =================================================
# BENEISH M-SCORE INPUTS
# =================================================
st.header("Beneish M-Score (Earnings Manipulation Risk)")

st.subheader("Current Year Data")
sales_cy = st.number_input("Sales (Current Year)", min_value=0.01)
receivables_cy = st.number_input("Receivables (Current Year)", min_value=0.01)
gross_profit_cy = st.number_input("Gross Profit (Current Year)", min_value=0.01)
total_assets_cy = st.number_input("Total Assets (Current Year)", min_value=0.01)
ppe_cy = st.number_input("PPE (Current Year)", min_value=0.01)
depreciation_cy = st.number_input("Depreciation (Current Year)", min_value=0.01)
sga_cy = st.number_input("SG&A Expense (Current Year)", min_value=0.01)
total_debt_cy = st.number_input("Total Debt (Current Year)", min_value=0.01)
net_income = st.number_input("Net Income (Current Year)")
cash_flow_ops = st.number_input("Cash Flow from Operations")

st.subheader("Previous Year Data")
sales_py = st.number_input("Sales (Previous Year)", min_value=0.01)
receivables_py = st.number_input("Receivables (Previous Year)", min_value=0.01)
gross_profit_py = st.number_input("Gross Profit (Previous Year)", min_value=0.01)
total_assets_py = st.number_input("Total Assets (Previous Year)", min_value=0.01)
ppe_py = st.number_input("PPE (Previous Year)", min_value=0.01)
depreciation_py = st.number_input("Depreciation (Previous Year)", min_value=0.01)
sga_py = st.number_input("SG&A Expense (Previous Year)", min_value=0.01)
total_debt_py = st.number_input("Total Debt (Previous Year)", min_value=0.01)

st.divider()

# =================================================
# ALTMAN Z-SCORE INPUTS
# =================================================
st.header("Altman Z-Score (Bankruptcy Risk)")

working_capital = st.number_input("Working Capital", min_value=0.01)
retained_earnings = st.number_input("Retained Earnings", min_value=0.01)
ebit = st.number_input("EBIT", min_value=0.01)
market_value_equity = st.number_input("Market Value of Equity", min_value=0.01)
total_liabilities = st.number_input("Total Liabilities", min_value=0.01)

st.divider()

# =================================================
# CALCULATION FUNCTIONS
# =================================================
def calculate_beneish_m_score(d):
    DSRI = (d["receivables_cy"] / d["sales_cy"]) / (d["receivables_py"] / d["sales_py"])
    GMI = (d["gross_profit_py"] / d["sales_py"]) / (d["gross_profit_cy"] / d["sales_cy"])
    AQI = (1 - (d["ppe_cy"] / d["total_assets_cy"])) / (1 - (d["ppe_py"] / d["total_assets_py"]))
    SGI = d["sales_cy"] / d["sales_py"]
    DEPI = (d["depreciation_py"] / (d["depreciation_py"] + d["ppe_py"])) / \
           (d["depreciation_cy"] / (d["depreciation_cy"] + d["ppe_cy"]))
    SGAI = (d["sga_cy"] / d["sales_cy"]) / (d["sga_py"] / d["sales_py"])
    LVGI = (d["total_debt_cy"] / d["total_assets_cy"]) / (d["total_debt_py"] / d["total_assets_py"])
    TATA = (d["net_income"] - d["cash_flow_ops"]) / d["total_assets_cy"]

    return (
        -4.84
        + 0.92 * DSRI
        + 0.528 * GMI
        + 0.404 * AQI
        + 0.892 * SGI
        + 0.115 * DEPI
        - 0.172 * SGAI
        + 4.679 * TATA
        - 0.327 * LVGI
    )

def calculate_altman_z_score(d):
    X1 = d["working_capital"] / d["total_assets_cy"]
    X2 = d["retained_earnings"] / d["total_assets_cy"]
    X3 = d["ebit"] / d["total_assets_cy"]
    X4 = d["market_value_equity"] / d["total_liabilities"]
    X5 = d["sales_cy"] / d["total_assets_cy"]

    return (1.2 * X1 +
            1.4 * X2 +
            3.3 * X3 +
            0.6 * X4 +
            1.0 * X5)

def combined_risk(beneish, altman):
    if altman < 1.81:
        return "🔴 SEVERE RISK", "High bankruptcy risk"
    elif beneish > -1.78 and altman <= 2.99:
        return "🔴 HIGH RISK", "Manipulation risk + weak financials"
    elif beneish > -1.78:
        return "⚠️ ACCOUNTING RISK", "Possible earnings manipulation"
    elif altman <= 2.99:
        return "⚠️ FINANCIAL WATCH", "Moderate financial risk"
    else:
        return "✅ LOW RISK", "Healthy financials and clean earnings"

# =================================================
# BUTTON & OUTPUT
# =================================================
if st.button("Calculate Combined Risk"):
    data = {
        "sales_cy": sales_cy,
        "receivables_cy": receivables_cy,
        "gross_profit_cy": gross_profit_cy,
        "total_assets_cy": total_assets_cy,
        "ppe_cy": ppe_cy,
        "depreciation_cy": depreciation_cy,
        "sga_cy": sga_cy,
        "total_debt_cy": total_debt_cy,
        "net_income": net_income,
        "cash_flow_ops": cash_flow_ops,
        "sales_py": sales_py,
        "receivables_py": receivables_py,
        "gross_profit_py": gross_profit_py,
        "total_assets_py": total_assets_py,
        "ppe_py": ppe_py,
        "depreciation_py": depreciation_py,
        "sga_py": sga_py,
        "total_debt_py": total_debt_py,
        "working_capital": working_capital,
        "retained_earnings": retained_earnings,
        "ebit": ebit,
        "market_value_equity": market_value_equity,
        "total_liabilities": total_liabilities
    }

    beneish_score = calculate_beneish_m_score(data)
    altman_score = calculate_altman_z_score(data)
    verdict, reason = combined_risk(beneish_score, altman_score)

    st.subheader("📌 Results")
    st.write("**Beneish M-Score:**", round(beneish_score, 2))
    st.write("**Altman Z-Score:**", round(altman_score, 2))
    st.write("**Final Verdict:**", verdict)
    st.write("**Explanation:**", reason)
