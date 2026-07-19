"""
app.py
------
2026 Tech Career Market Dashboard - helps students explore which roles are
growing, what skills they require, and what fresher salary bands look like,
with every claim traceable to a real, cited source.

Run with: streamlit run app.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import pandas as pd
import plotly.express as px
import streamlit as st

from src.career_insights import generate_insights, answer_query

st.set_page_config(page_title="2026 Tech Career Market Dashboard", layout="wide", initial_sidebar_state="expanded")

# ---------------- Custom styling ----------------
# Widens the sidebar (default is too narrow for multi-word category pills),
# stops metric values from truncating, and adds breathing room around cards.
st.markdown("""
<style>
    section[data-testid="stSidebar"] {
        width: 340px !important;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.4rem;
        white-space: normal;
        overflow: visible;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(255,255,255,0.04);
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 6px;
    }
    h3 { margin-top: 0.5rem; }
    div[data-testid="stExpander"] { border-radius: 10px; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    roles = pd.read_csv("data/roles.csv")
    trends = pd.read_csv("data/market_trends.csv")
    return roles, trends


roles_df, trends_df = load_data()

st.title("🎯 2026 Tech Career Market Dashboard")
st.caption(
    "Curated, source-cited data on in-demand tech roles, required skills, and fresher "
    "salary bands in India — built to help students prioritize what to learn next."
)

# ---------------- Sidebar Filters ----------------
st.sidebar.header("🔧 Filters")

with st.sidebar.expander("Category", expanded=True):
    all_categories = sorted(roles_df["category"].unique())
    categories = []
    for cat in all_categories:
        if st.checkbox(cat, value=True, key=f"cat_{cat}"):
            categories.append(cat)

with st.sidebar.expander("Growth outlook", expanded=True):
    all_growth = ["Very High", "High", "Moderate"]
    all_growth = [g for g in all_growth if g in roles_df["growth_outlook"].unique()]
    growth_filter = []
    for g in all_growth:
        if st.checkbox(g, value=True, key=f"growth_{g}"):
            growth_filter.append(g)

st.sidebar.markdown("**Fresher salary range (LPA)**")
salary_range = st.sidebar.slider(
    "Fresher salary range (LPA)",
    min_value=float(roles_df["fresher_min_lpa"].min()),
    max_value=float(roles_df["fresher_max_lpa"].max()),
    value=(float(roles_df["fresher_min_lpa"].min()), float(roles_df["fresher_max_lpa"].max())),
    label_visibility="collapsed",
)

if st.sidebar.button("Reset all filters"):
    st.rerun()

filtered = roles_df[
    (roles_df["category"].isin(categories))
    & (roles_df["growth_outlook"].isin(growth_filter))
    & (roles_df["fresher_max_lpa"] >= salary_range[0])
    & (roles_df["fresher_min_lpa"] <= salary_range[1])
]

if filtered.empty:
    st.warning("No roles match your current filters. Try widening your selection in the sidebar.")
    st.stop()

# ---------------- KPI Row (always visible, above tabs) ----------------
k1, k2, k3 = st.columns(3)
k1.metric("Roles Tracked", len(filtered))
avg_salary = ((filtered["fresher_min_lpa"] + filtered["fresher_max_lpa"]) / 2).mean()
k2.metric("Avg Fresher Salary", f"₹{avg_salary:.1f} LPA")
very_high = (filtered["growth_outlook"] == "Very High").sum()
k3.metric("'Very High' Growth Roles", very_high)

st.write("")

# ---------------- Tabs ----------------
tab_overview, tab_charts, tab_explorer, tab_market = st.tabs(
    ["💡 Insights", "📊 Charts", "🔍 Role Explorer", "📈 Market Signals"]
)

# ===== TAB 1: Insights =====
with tab_overview:
    st.subheader("Auto-Generated Insights")
    st.caption("Recomputed live from your current filter selection — every point is grounded in the data, not AI-guessed.")
    for point in generate_insights(filtered):
        st.markdown(f"- {point}")

    st.write("")
    st.subheader("💬 Ask a question")
    query = st.text_input(
        "Try: 'highest paying role', 'most accessible role', 'most common skills', or 'tell me about Data Analyst'",
        label_visibility="collapsed",
        placeholder="Ask a question about the filtered roles..."
    )
    if query:
        st.info(answer_query(filtered, filtered, query))

# ===== TAB 2: Charts =====
with tab_charts:
    plot_df = filtered.copy()
    plot_df["mid_salary"] = (plot_df["fresher_min_lpa"] + plot_df["fresher_max_lpa"]) / 2
    plot_df = plot_df.sort_values("mid_salary", ascending=True)
    fig = px.bar(
        plot_df, x="fresher_max_lpa", y="role", orientation="h",
        base="fresher_min_lpa", title="Fresher Salary Range by Role (LPA)",
        color="category", height=max(350, 40 * len(plot_df))
    )
    fig.update_layout(xaxis_title="LPA", yaxis_title="", legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig, use_container_width=True)

    st.write("")
    c1, c2 = st.columns(2)

    with c1:
        all_skills = filtered["key_skills"].str.split(",").explode().str.strip()
        skill_counts = all_skills.value_counts().head(10).reset_index()
        skill_counts.columns = ["skill", "count"]
        fig = px.bar(
            skill_counts, x="count", y="skill", orientation="h",
            title="Most In-Demand Skills", height=420
        )
        fig.update_layout(yaxis={'categoryorder': 'total ascending'}, yaxis_title="", xaxis_title="Roles requiring this skill")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        cat_counts = filtered["category"].value_counts().reset_index()
        cat_counts.columns = ["category", "count"]
        fig = px.pie(cat_counts, names="category", values="count", title="Roles by Category", height=420)
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    st.write("")
    growth_counts = filtered["growth_outlook"].value_counts().reindex(["Very High", "High", "Moderate"]).dropna().reset_index()
    growth_counts.columns = ["growth_outlook", "count"]
    fig = px.bar(
        growth_counts, x="growth_outlook", y="count", title="Roles by Growth Outlook",
        color="growth_outlook", height=350,
        color_discrete_map={"Very High": "#e74c3c", "High": "#f39c12", "Moderate": "#3498db"}
    )
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Number of roles")
    st.plotly_chart(fig, use_container_width=True)

# ===== TAB 3: Role Explorer =====
with tab_explorer:
    st.subheader("Select a role to see full details")
    selected_role = st.selectbox("Role", options=filtered["role"].tolist(), label_visibility="collapsed")
    row = filtered[filtered["role"] == selected_role].iloc[0]

    with st.container(border=True):
        st.markdown(f"## {row['role']}")
        badge_col1, badge_col2 = st.columns(2)
        badge_col1.markdown(f"**Category:** {row['category']}")
        badge_col2.markdown(f"**Growth outlook:** {row['growth_outlook']}")

        st.markdown(f"### 💰 Fresher salary: ₹{row['fresher_min_lpa']:.1f}–{row['fresher_max_lpa']:.1f} LPA")

        st.markdown("**Key skills:**")
        skill_list = [s.strip() for s in row["key_skills"].split(",")]
        skill_badges = " &nbsp; ".join([f"`{s}`" for s in skill_list])
        st.markdown(skill_badges)

        st.markdown(f"**Notes:** {row['notes']}")
        st.markdown(f"**Source:** [{row['source_name']}]({row['source_url']})")

    st.write("")
    st.caption("All roles in current filter:")
    display_df = filtered[["role", "category", "growth_outlook", "fresher_min_lpa", "fresher_max_lpa"]].copy()
    display_df.columns = ["Role", "Category", "Growth", "Min LPA", "Max LPA"]
    st.dataframe(display_df, use_container_width=True, hide_index=True)

# ===== TAB 4: Market Signals =====
with tab_market:
    st.subheader("Overall Market Signals (India, 2026)")
    st.caption("High-level hiring statistics, independent of the role filters above.")

    for _, row in trends_df.iterrows():
        with st.container(border=True):
            m1, m2 = st.columns([1, 2])
            with m1:
                st.metric(row["metric"], row["value"])
            with m2:
                st.markdown(f"**{row['period']}**")
                st.markdown(row["note"])
                st.markdown(f"[{row['source_name']}]({row['source_url']})")

st.write("")
st.divider()
st.caption(
    "Data compiled and paraphrased from multiple public sources (see Role Explorer and Market Signals "
    "tabs for citations). Salary figures are indicative ranges reported by third-party sources as of "
    "mid-2026, not guarantees — always cross-check current listings before making decisions."
)
