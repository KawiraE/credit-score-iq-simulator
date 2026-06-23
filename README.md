# 📊 ScoreIQ — FICO-Style Credit Score Simulator

> **Credit Analyst Portfolio Project** — an interactive tool that estimates a FICO-style credit score from key financial inputs, explains the contributing factors, and generates a personalized improvement roadmap.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app-name.streamlit.app)

---

## 🚀 Live Demo

👉 **[Launch on Streamlit Cloud](https://your-app-name.streamlit.app)**

---

## 📌 About This Project

This simulator demonstrates practical credit risk concepts used by analysts at banks, credit bureaus, and fintech firms. It implements the **standard FICO scoring factor weights** to estimate a score from 300–850 and surface improvement recommendations.

### FICO Factor Weights Applied

| Factor | Weight | Input Used |
|---|---|---|
| Payment History | **35%** | Repayment pattern (dropdown) |
| Amounts Owed | **30%** | Credit utilization % + Debt-to-Income ratio |
| Length of Credit History | **15%** | Years of credit history |
| New Credit | **10%** | Number of recent hard inquiries |
| Credit Mix | **10%** | Longest loan tenure (proxy) |

### Features
- **Animated score gauge** across 5 FICO bands (Poor → Exceptional)
- **Factor breakdown bar chart** showing each category's contribution
- **Improvement Roadmap** with prioritized, impact-quantified tips
- **What-If Sensitivity Analysis** — shows how specific changes affect your score
- **Methodology tab** explaining the scoring model transparently

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.11+ | Core language |
| Streamlit | Interactive web UI |
| Plotly | Score gauge & factor charts |
| Pandas | Tabular data display |

---

## 💻 Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/scoreiq-credit-simulator.git
cd scoreiq-credit-simulator

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the app
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## 📁 Project Structure

```
scoreiq-credit-simulator/
├── app.py                   # Main Streamlit application
├── requirements.txt         # Python dependencies
├── .streamlit/
│   └── config.toml          # Theme & server config
├── .gitignore
└── README.md
```

---

## 📐 Scoring Methodology

A composite score (0–100) is calculated using the FICO weights above, then linearly mapped to the 300–850 range:

```
composite = payment × 0.35 + amounts_owed × 0.30 + history × 0.15 + inquiries × 0.10 + tenure × 0.10
fico_estimate = 300 + composite × income_modifier × 5.5
```

An **income-capacity modifier** (0.65–1.00) reflects the indirect influence of income on repayment capacity. This is not a direct FICO factor but is used by lenders in underwriting.

---

## ⚠️ Disclaimer

This is an **educational tool** built for portfolio demonstration purposes. It does not access credit bureau data and cannot replicate the exact proprietary FICO® algorithm. For your actual credit score, visit [AnnualCreditReport.com](https://www.annualcreditreport.com). FICO® is a registered trademark of Fair Isaac Corporation.

---

## 👤 Author

**Kevin Kamau** — Product Launch Manager & Credit Analyst  
[LinkedIn](https://linkedin.com/in/YOUR_PROFILE) · [GitHub](https://github.com/YOUR_USERNAME)
