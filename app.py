"""
ScoreIQ — FICO-Style Credit Score Simulator
Credit Analyst Portfolio Project
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from dataclasses import dataclass, field
from typing import List, Tuple

# ─── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="ScoreIQ · Credit Score Simulator",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────

st.markdown("""
<style>
    /* Main font and background */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Score band pill */
    .score-pill {
        display: inline-block;
        padding: 6px 18px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 1.1rem;
        margin-bottom: 4px;
    }

    /* Tip cards */
    .tip-high {
        background: #fff1f2;
        border-left: 4px solid #ef4444;
        padding: 12px 16px;
        border-radius: 6px;
        margin-bottom: 10px;
    }
    .tip-medium {
        background: #fffbeb;
        border-left: 4px solid #f59e0b;
        padding: 12px 16px;
        border-radius: 6px;
        margin-bottom: 10px;
    }
    .tip-low {
        background: #f0fdf4;
        border-left: 4px solid #22c55e;
        padding: 12px 16px;
        border-radius: 6px;
        margin-bottom: 10px;
    }

    /* Metric cards */
    .metric-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 16px 20px;
        text-align: center;
    }

    /* Disclaimer */
    .disclaimer {
        background: #f1f5f9;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        padding: 14px 18px;
        font-size: 0.8rem;
        color: #64748b;
        margin-top: 24px;
    }

    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Header styling */
    .main-header {
        text-align: center;
        padding: 10px 0 20px 0;
    }
</style>
""", unsafe_allow_html=True)

# ─── Data Models ─────────────────────────────────────────────────────────────

@dataclass
class ScoreFactor:
    category: str
    weight: int        # percent weight in FICO model
    raw_score: float   # 0–100
    contribution: float

@dataclass
class Tip:
    priority: str      # "high" | "medium" | "low"
    title: str
    detail: str
    impact: str

@dataclass
class ScoreResult:
    score: int
    score_min: int
    score_max: int
    label: str
    color: str
    description: str
    factors: List[ScoreFactor]
    tips: List[Tip]

# ─── FICO Scoring Engine ──────────────────────────────────────────────────────

def compute_score(
    payment_history: str,
    credit_utilization: float,
    debt_to_income: float,
    years_of_history: float,
    recent_inquiries: int,
    loan_tenure: int,
    annual_income: float,
) -> ScoreResult:
    """
    FICO-style composite scoring engine.
    Weights: Payment History 35%, Amounts Owed 30%,
             History Length 15%, New Credit 10%, Credit Mix 10%
    """

    # 1. Payment History (35%)
    payment_map = {
        "Always on time — perfect record": 100.0,
        "Mostly on time — 1-2 late payments": 78.0,
        "Some late payments — 30-60 days late": 55.0,
        "Frequent late payments — 60-90 days": 30.0,
        "Very poor — defaults / collections": 10.0,
    }
    payment_score = payment_map.get(payment_history, 78.0)

    # 2. Amounts Owed — utilization (⅔) + DTI (⅓) → 30%
    if credit_utilization <= 10:
        util_score = 100
    elif credit_utilization <= 20:
        util_score = 90
    elif credit_utilization <= 30:
        util_score = 75
    elif credit_utilization <= 50:
        util_score = 55
    elif credit_utilization <= 75:
        util_score = 30
    else:
        util_score = 10

    if debt_to_income <= 15:
        dti_score = 100
    elif debt_to_income <= 25:
        dti_score = 88
    elif debt_to_income <= 36:
        dti_score = 72
    elif debt_to_income <= 43:
        dti_score = 55
    elif debt_to_income <= 60:
        dti_score = 35
    elif debt_to_income <= 100:
        dti_score = 20
    else:
        dti_score = 5

    amounts_owed_score = util_score * 0.67 + dti_score * 0.33

    # 3. Credit History Length (15%)
    if years_of_history >= 20:
        history_score = 100
    elif years_of_history >= 10:
        history_score = 85
    elif years_of_history >= 7:
        history_score = 70
    elif years_of_history >= 4:
        history_score = 52
    elif years_of_history >= 2:
        history_score = 35
    elif years_of_history >= 1:
        history_score = 22
    else:
        history_score = 10

    # 4. New Credit / Inquiries (10%)
    if recent_inquiries == 0:
        inquiry_score = 100
    elif recent_inquiries == 1:
        inquiry_score = 90
    elif recent_inquiries == 2:
        inquiry_score = 78
    elif recent_inquiries <= 4:
        inquiry_score = 60
    elif recent_inquiries <= 6:
        inquiry_score = 40
    elif recent_inquiries <= 9:
        inquiry_score = 22
    else:
        inquiry_score = 10

    # 5. Loan Tenure / Credit Mix proxy (10%)
    if loan_tenure >= 120:
        tenure_score = 100
    elif loan_tenure >= 60:
        tenure_score = 85
    elif loan_tenure >= 36:
        tenure_score = 68
    elif loan_tenure >= 24:
        tenure_score = 52
    elif loan_tenure >= 12:
        tenure_score = 38
    else:
        tenure_score = 22

    # Income modifier — indirect capacity signal (max ±15%)
    if annual_income >= 120_000:
        income_boost = 1.00
    elif annual_income >= 80_000:
        income_boost = 0.95
    elif annual_income >= 50_000:
        income_boost = 0.88
    elif annual_income >= 30_000:
        income_boost = 0.80
    elif annual_income >= 15_000:
        income_boost = 0.72
    else:
        income_boost = 0.65

    # Composite (0–100)
    composite = (
        payment_score * 0.35
        + amounts_owed_score * 0.30
        + history_score * 0.15
        + inquiry_score * 0.10
        + tenure_score * 0.10
    )

    # Map to FICO 300–850
    raw_fico = 300 + composite * income_boost * 5.5
    score = int(max(300, min(850, round(raw_fico))))

    # Score band
    if score < 580:
        label, color, desc = "Poor", "#dc2626", \
            "Significantly limits credit options; typically results in higher rates or denials."
        score_min, score_max = 300, 579
    elif score < 670:
        label, color, desc = "Fair", "#ea580c", \
            "Below-average score; may be approved for some products but at unfavorable rates."
        score_min, score_max = 580, 669
    elif score < 740:
        label, color, desc = "Good", "#ca8a04", \
            "Near or above average; qualifies for most credit at reasonable rates."
        score_min, score_max = 670, 739
    elif score < 800:
        label, color, desc = "Very Good", "#16a34a", \
            "Above-average score earning better-than-average rates from most lenders."
        score_min, score_max = 740, 799
    else:
        label, color, desc = "Exceptional", "#0d9488", \
            "Demonstrates exceptional credit management; earns the best available rates."
        score_min, score_max = 800, 850

    factors = [
        ScoreFactor("Payment History",       35, round(payment_score),        round(payment_score * 0.35)),
        ScoreFactor("Amounts Owed",          30, round(amounts_owed_score),   round(amounts_owed_score * 0.30)),
        ScoreFactor("Credit History Length", 15, round(history_score),        round(history_score * 0.15)),
        ScoreFactor("New Credit / Inquiries",10, round(inquiry_score),        round(inquiry_score * 0.10)),
        ScoreFactor("Loan Tenure / Mix",     10, round(tenure_score),         round(tenure_score * 0.10)),
    ]

    # Tips
    tips: List[Tip] = []

    if payment_history != "Always on time — perfect record":
        tips.append(Tip(
            priority="high",
            title="Set up autopay immediately",
            detail=(
                "Payment history is the single biggest FICO factor at 35%. Even one missed payment "
                "can drop your score 60–110 points. Autopay for at least the minimum payment "
                "eliminates this risk entirely."
            ),
            impact="+60 to +110 pts over 12 months",
        ))

    if credit_utilization > 30:
        tips.append(Tip(
            priority="high",
            title=f"Reduce credit utilization below 30% (currently {credit_utilization:.0f}%)",
            detail=(
                "Paying down revolving balances or requesting a credit limit increase lowers "
                "your utilization ratio. The sweet spot is under 10% for maximum scoring benefit."
            ),
            impact="+20 to +50 pts once below 30%",
        ))

    if debt_to_income > 43:
        tips.append(Tip(
            priority="high",
            title=f"Reduce debt-to-income ratio (currently {debt_to_income:.0f}%)",
            detail=(
                "Your DTI exceeds the 43% threshold lenders use for qualified mortgages. "
                "Use the debt avalanche method — pay highest-interest debt first — to free up "
                "income and improve creditworthiness."
            ),
            impact="Significantly improves loan approval odds",
        ))

    if recent_inquiries >= 3:
        tips.append(Tip(
            priority="medium",
            title=f"Pause new credit applications ({recent_inquiries} hard inquiries)",
            detail=(
                "Each hard inquiry can lower your score by 5–10 points and stays on your report "
                "for 2 years. A 6-month pause on applications allows your score to recover naturally."
            ),
            impact="+5 to +10 pts per inquiry that ages off",
        ))

    if years_of_history < 4:
        tips.append(Tip(
            priority="medium",
            title="Lengthen your credit history",
            detail=(
                "Keep your oldest accounts open and active even if unused. Consider becoming "
                "an authorized user on a trusted family member's long-standing account to "
                "inherit their credit history length."
            ),
            impact="+10 to +25 pts over 2–4 years",
        ))

    if credit_utilization <= 30 and payment_history == "Always on time — perfect record" and recent_inquiries <= 2:
        tips.append(Tip(
            priority="low",
            title="Diversify your credit mix",
            detail=(
                "If you only hold one credit type (e.g., only credit cards), adding an installment "
                "loan (auto, personal) or vice versa demonstrates you can manage multiple types "
                "responsibly — worth up to 10% of your score."
            ),
            impact="+5 to +15 pts over time",
        ))

    if not tips:
        tips.append(Tip(
            priority="low",
            title="Maintain your excellent credit habits",
            detail=(
                "Your profile is in great shape. Continue paying on time, keeping utilization low, "
                "and limiting new applications. Review your full credit report annually at "
                "AnnualCreditReport.com to catch any errors."
            ),
            impact="Sustain 800+ score long-term",
        ))

    return ScoreResult(
        score=score,
        score_min=score_min,
        score_max=score_max,
        label=label,
        color=color,
        description=desc,
        factors=factors,
        tips=tips,
    )

# ─── Chart Helpers ────────────────────────────────────────────────────────────

def make_gauge(score: int, color: str) -> go.Figure:
    """Plotly gauge chart for FICO score."""
    # Color zones: Poor, Fair, Good, Very Good, Exceptional
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"font": {"size": 52, "color": color, "family": "DM Sans"}, "suffix": ""},
        gauge={
            "axis": {
                "range": [300, 850],
                "tickvals": [300, 580, 670, 740, 800, 850],
                "ticktext": ["300", "580", "670", "740", "800", "850"],
                "tickfont": {"size": 10, "color": "#94a3b8"},
            },
            "bar": {"color": color, "thickness": 0.25},
            "bgcolor": "white",
            "borderwidth": 0,
            "steps": [
                {"range": [300, 580], "color": "#fef2f2"},
                {"range": [580, 670], "color": "#fff7ed"},
                {"range": [670, 740], "color": "#fefce8"},
                {"range": [740, 800], "color": "#f0fdf4"},
                {"range": [800, 850], "color": "#f0fdfa"},
            ],
            "threshold": {
                "line": {"color": color, "width": 3},
                "thickness": 0.75,
                "value": score,
            },
        },
    ))
    fig.update_layout(
        height=260,
        margin=dict(l=20, r=20, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": "DM Sans"},
    )
    return fig


def make_factor_bars(factors: List[ScoreFactor]) -> go.Figure:
    """Horizontal bar chart of factor raw scores."""
    cats = [f.category for f in factors]
    scores = [f.raw_score for f in factors]
    weights = [f.weight for f in factors]

    bar_colors = []
    for s in scores:
        if s >= 80:
            bar_colors.append("#22c55e")
        elif s >= 60:
            bar_colors.append("#eab308")
        elif s >= 40:
            bar_colors.append("#f97316")
        else:
            bar_colors.append("#ef4444")

    fig = go.Figure(go.Bar(
        y=[f"{c} ({w}%)" for c, w in zip(cats, weights)],
        x=scores,
        orientation="h",
        marker_color=bar_colors,
        text=[f"{s}/100" for s in scores],
        textposition="outside",
        textfont={"size": 11},
    ))
    fig.update_layout(
        xaxis=dict(range=[0, 115], showticklabels=False, showgrid=False, zeroline=False),
        yaxis=dict(tickfont={"size": 12}),
        height=220,
        margin=dict(l=10, r=60, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        font={"family": "DM Sans"},
    )
    return fig


def make_score_range_bar(score: int) -> go.Figure:
    """Stacked bar showing where the score falls across all bands."""
    bands = [
        ("Poor",       300, 579, "#dc2626"),
        ("Fair",       580, 669, "#ea580c"),
        ("Good",       670, 739, "#ca8a04"),
        ("Very Good",  740, 799, "#16a34a"),
        ("Exceptional",800, 850, "#0d9488"),
    ]
    fig = go.Figure()
    for label, lo, hi, clr in bands:
        width = hi - lo + 1
        fig.add_trace(go.Bar(
            x=[width], y=["Score Range"],
            orientation="h",
            marker_color=clr,
            opacity=0.25,
            name=f"{label} ({lo}–{hi})",
            hovertemplate=f"<b>{label}</b><br>{lo}–{hi}<extra></extra>",
        ))
    # Overlay score marker
    fig.add_vline(
        x=score - 300,
        line_color="#1e293b",
        line_width=2.5,
        annotation_text=f"  {score}",
        annotation_font_size=13,
        annotation_font_color="#1e293b",
    )
    fig.update_layout(
        barmode="stack",
        height=80,
        margin=dict(l=10, r=20, t=5, b=5),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        yaxis=dict(visible=False),
        xaxis=dict(
            showticklabels=False, showgrid=False,
            range=[0, 551], zeroline=False,
        ),
        font={"family": "DM Sans"},
    )
    return fig

# ─── Sidebar Inputs ───────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 📋 Your Financial Profile")
    st.markdown("---")

    payment_history = st.selectbox(
        "💳 Repayment History",
        options=[
            "Always on time — perfect record",
            "Mostly on time — 1-2 late payments",
            "Some late payments — 30-60 days late",
            "Frequent late payments — 60-90 days",
            "Very poor — defaults / collections",
        ],
        help="The most important FICO factor (35%). Reflects your track record of on-time payments.",
    )

    st.markdown("---")

    credit_utilization = st.slider(
        "📊 Credit Utilization (%)",
        min_value=0, max_value=100, value=20, step=1,
        help="% of your total revolving credit limit currently in use. Ideal: under 10%. Max recommended: 30%.",
    )

    debt_to_income = st.slider(
        "⚖️ Debt-to-Income Ratio (%)",
        min_value=0, max_value=200, value=25, step=1,
        help="Monthly debt payments ÷ gross monthly income × 100. Lenders prefer below 36%; 43% is the mortgage max.",
    )

    years_of_history = st.slider(
        "🕐 Years of Credit History",
        min_value=0.0, max_value=50.0, value=5.0, step=0.5,
        help="Average age of all your open credit accounts. Longer history = stronger score.",
    )

    recent_inquiries = st.slider(
        "🔍 Recent Hard Inquiries (last 12 months)",
        min_value=0, max_value=20, value=1, step=1,
        help="Hard inquiries from new credit applications. Each can reduce your score by 5–10 pts for up to 2 years.",
    )

    loan_tenure = st.slider(
        "📅 Longest Loan Tenure (months)",
        min_value=1, max_value=360, value=36, step=1,
        help="Duration of your longest active loan. Longer tenures indicate stable credit relationships.",
    )

    annual_income = st.number_input(
        "💰 Annual Income (USD)",
        min_value=1_000, max_value=10_000_000,
        value=60_000, step=5_000,
        help="Gross annual income. Not a direct FICO factor but influences debt repayment capacity.",
    )

    st.markdown("---")
    calculate = st.button("🧮 Calculate My Score", use_container_width=True, type="primary")

# ─── Main Page ────────────────────────────────────────────────────────────────

# Header
st.markdown("""
<div class="main-header">
    <h1 style="font-size:2rem; font-weight:800; margin-bottom:4px;">📊 ScoreIQ</h1>
    <p style="color:#64748b; font-size:1rem; margin:0;">FICO-Style Credit Score Simulator &nbsp;·&nbsp; Credit Analyst Portfolio</p>
</div>
""", unsafe_allow_html=True)

# Score legend
legend_cols = st.columns(5)
bands_legend = [
    ("🔴 Poor",        "300–579"),
    ("🟠 Fair",        "580–669"),
    ("🟡 Good",        "670–739"),
    ("🟢 Very Good",   "740–799"),
    ("🩵 Exceptional", "800–850"),
]
for col, (lbl, rng) in zip(legend_cols, bands_legend):
    col.markdown(f"<div style='text-align:center;font-size:0.78rem;'><b>{lbl}</b><br><span style='color:#94a3b8'>{rng}</span></div>", unsafe_allow_html=True)

st.markdown("---")

# ─── Results ─────────────────────────────────────────────────────────────────

if calculate or "result" in st.session_state:
    if calculate:
        result = compute_score(
            payment_history=payment_history,
            credit_utilization=credit_utilization,
            debt_to_income=debt_to_income,
            years_of_history=years_of_history,
            recent_inquiries=recent_inquiries,
            loan_tenure=loan_tenure,
            annual_income=annual_income,
        )
        st.session_state["result"] = result
    else:
        result = st.session_state["result"]

    col_gauge, col_details = st.columns([1, 1.1], gap="large")

    with col_gauge:
        st.plotly_chart(make_gauge(result.score, result.color), use_container_width=True)
        st.plotly_chart(make_score_range_bar(result.score), use_container_width=True)

        st.markdown(
            f"""<div style="text-align:center; margin-top:-8px;">
            <span class="score-pill" style="background:{result.color}22; color:{result.color};">
                {result.label} &nbsp;·&nbsp; {result.score_min}–{result.score_max}
            </span>
            <p style="color:#64748b; font-size:0.85rem; margin-top:8px;">{result.description}</p>
            </div>""",
            unsafe_allow_html=True
        )

    with col_details:
        st.markdown("### Factor Breakdown")
        st.plotly_chart(make_factor_bars(result.factors), use_container_width=True)

        # Factor detail table
        factor_df = pd.DataFrame([
            {
                "Factor": f.category,
                "FICO Weight": f"{f.weight}%",
                "Your Score": f"{f.raw_score}/100",
                "Contribution": f"{f.contribution} pts",
            }
            for f in result.factors
        ])
        st.dataframe(
            factor_df,
            use_container_width=True,
            hide_index=True,
        )

    st.markdown("---")

    # ─── Improvement Tips ────────────────────────────────────────────────────
    st.markdown(f"### 🗺️ Improvement Roadmap  &nbsp; <span style='font-size:0.85rem; color:#94a3b8;'>{len(result.tips)} recommendation{'s' if len(result.tips) != 1 else ''}</span>", unsafe_allow_html=True)

    tip_cols = st.columns(min(len(result.tips), 2))
    tip_class = {"high": "tip-high", "medium": "tip-medium", "low": "tip-low"}
    tip_icon  = {"high": "🔴", "medium": "🟡", "low": "🟢"}
    tip_label = {"high": "High Impact", "medium": "Medium Impact", "low": "Maintain"}

    for i, tip in enumerate(result.tips):
        col = tip_cols[i % len(tip_cols)]
        with col:
            st.markdown(f"""
            <div class="{tip_class[tip.priority]}">
                <b>{tip_icon[tip.priority]} {tip.title}</b>
                <span style="background:#00000010; padding:1px 8px; border-radius:999px; font-size:0.72rem; margin-left:6px;">{tip_label[tip.priority]}</span>
                <p style="margin:6px 0 4px 0; font-size:0.88rem; color:#374151;">{tip.detail}</p>
                <span style="font-size:0.78rem; color:#0d9488; font-weight:600;">📈 {tip.impact}</span>
            </div>
            """, unsafe_allow_html=True)

    # ─── Score Sensitivity Table ──────────────────────────────────────────────
    with st.expander("🔬 What-If Scenarios — Sensitivity Analysis"):
        st.markdown("See how individual changes would affect your estimated score:")

        scenarios = []

        # Scenario: perfect payment history
        r_pay = compute_score("Always on time — perfect record", credit_utilization, debt_to_income,
                              years_of_history, recent_inquiries, loan_tenure, annual_income)
        scenarios.append(("Payment history → Perfect", r_pay.score, r_pay.score - result.score))

        # Scenario: reduce utilization to 10%
        r_util = compute_score(payment_history, 10, debt_to_income,
                               years_of_history, recent_inquiries, loan_tenure, annual_income)
        scenarios.append(("Credit utilization → 10%", r_util.score, r_util.score - result.score))

        # Scenario: zero inquiries
        r_inq = compute_score(payment_history, credit_utilization, debt_to_income,
                              years_of_history, 0, loan_tenure, annual_income)
        scenarios.append(("Hard inquiries → 0", r_inq.score, r_inq.score - result.score))

        # Scenario: DTI to 25%
        r_dti = compute_score(payment_history, credit_utilization, 25,
                              years_of_history, recent_inquiries, loan_tenure, annual_income)
        scenarios.append(("DTI → 25%", r_dti.score, r_dti.score - result.score))

        # Scenario: 10 years history
        r_hist = compute_score(payment_history, credit_utilization, debt_to_income,
                               10, recent_inquiries, loan_tenure, annual_income)
        scenarios.append(("Credit history → 10 years", r_hist.score, r_hist.score - result.score))

        scenario_df = pd.DataFrame(scenarios, columns=["Scenario", "Estimated Score", "Score Change"])
        scenario_df["Score Change"] = scenario_df["Score Change"].apply(
            lambda x: f"+{x}" if x > 0 else str(x)
        )
        st.dataframe(scenario_df, use_container_width=True, hide_index=True)

else:
    # Empty state
    st.markdown("""
    <div style="text-align:center; padding: 60px 20px; color: #94a3b8;">
        <div style="font-size: 3rem; margin-bottom: 16px;">📊</div>
        <h3 style="color: #64748b;">Your estimated score will appear here</h3>
        <p>Adjust the sliders in the sidebar, then click <b>Calculate My Score</b>.</p>
    </div>
    """, unsafe_allow_html=True)

# ─── Methodology Expander ─────────────────────────────────────────────────────

with st.expander("📖 Methodology — How This Score Is Calculated"):
    st.markdown("""
    This simulator applies the **standard FICO scoring factor weights** to your inputs:

    | Factor | Weight | What It Measures |
    |--------|--------|-----------------|
    | Payment History | **35%** | On-time vs. late payment track record |
    | Amounts Owed | **30%** | Credit utilization + debt-to-income ratio |
    | Length of Credit History | **15%** | Age of oldest/newest account, average age |
    | New Credit | **10%** | Hard inquiries from recent credit applications |
    | Credit Mix | **10%** | Variety of credit types (cards, loans, mortgages) |

    **Score mapping:** A composite 0–100 score is computed using the weights above, then linearly mapped to the 300–850 FICO range. An income-capacity modifier (0.65–1.00) reflects indirect repayment ability.

    **Limitations:** This is an educational estimate only. It does not access your actual credit bureau data and cannot replicate the exact FICO® Score algorithm, which is proprietary.
    """)

# ─── Disclaimer ───────────────────────────────────────────────────────────────

st.markdown("""
<div class="disclaimer">
    <b>⚠️ Disclaimer:</b> ScoreIQ is an educational tool that uses publicly documented FICO scoring weights
    to generate an <i>estimated</i> score range. It does not reflect your actual FICO® Score or any
    bureau-computed credit score. For your real score, visit
    <a href="https://www.annualcreditreport.com" target="_blank">AnnualCreditReport.com</a>
    or check through your bank or card issuer. FICO® is a registered trademark of Fair Isaac Corporation.
</div>
""", unsafe_allow_html=True)
