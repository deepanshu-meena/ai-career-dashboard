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

st.set_page_config(page_title="2026 Tech Career Market Dashboard", layout="wide")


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
st.sidebar.header("Filters")
categories = st.sidebar.multiselect(
    "Category", options=sorted(roles_df["category"].unique()), default=list(roles_df["category"].unique())
)
growth_filter = st.sidebar.multiselect(
    "Growth outlook", options=sorted(roles_df["growth_outlook"].unique()), default=list(roles_df["growth_outlook"].unique())
)
salary_range = st.sidebar.slider(
    "Fresher salary range (LPA)",
    min_value=float(roles_df["fresher_min_lpa"].min()),
    max_value=float(roles_df["fresher_max_lpa"].max()),
    value=(float(roles_df["fresher_min_lpa"].min()), float(roles_df["fresher_max_lpa"].max())),
)

filtered = roles_df[
    (roles_df["category"].isin(categories))
    & (roles_df["growth_outlook"].isin(growth_filter))
    & (roles_df["fresher_max_lpa"] >= salary_range[0])
    & (roles_df["fresher_min_lpa"] <= salary_range[1])
]

# ---------------- KPI Row ----------------
col1, col2, col3 = st.columns(3)
col1.metric("Roles Tracked", len(filtered))
avg_salary = ((filtered["fresher_min_lpa"] + filtered["fresher_max_lpa"]) / 2).mean() if len(filtered) else 0
col2.metric("Avg Fresher Salary", f"₹{avg_salary:.1f} LPA")
very_high = (filtered["growth_outlook"] == "Very High").sum()
col3.metric("'Very High' Growth Roles", very_high)

st.divider()

# ---------------- Market Trend Cards ----------------
st.subheader("📈 Overall Market Signals (India, 2026)")
tcols = st.columns(len(trends_df))
for i, (_, row) in enumerate(trends_df.iterrows()):
    with tcols[i % len(tcols)]:
        st.metric(row["metric"], row["value"], help=f"{row['note']} — Source: {row['source_name']}")

with st.expander("📚 View sources for market signals"):
    for _, row in trends_df.iterrows():
        st.markdown(f"- **{row['metric']}** ({row['period']}) — [{row['source_name']}]({row['source_url']})")

st.divider()

# ---------------- AI Insights Panel ----------------
st.subheader("🤖 Auto-Generated Insights")
for point in generate_insights(filtered):
    st.markdown(f"- {point}")

with st.expander("💬 Ask a question (e.g. 'highest paying role', 'tell me about Data Analyst')"):
    query = st.text_input("Your question")
    if query:
        st.markdown(f"**Answer:** {answer_query(filtered, filtered, query)}")

st.divider()

# ---------------- Charts ----------------
c1, c2 = st.columns(2)

with c1:
    plot_df = filtered.copy()
    plot_df["mid_salary"] = (plot_df["fresher_min_lpa"] + plot_df["fresher_max_lpa"]) / 2
    plot_df = plot_df.sort_values("mid_salary", ascending=True)
    fig = px.bar(
        plot_df, x="fresher_max_lpa", y="role", orientation="h",
        base="fresher_min_lpa", title="Fresher Salary Range by Role (LPA)",
        color="category"
    )
    fig.update_layout(xaxis_title="LPA")
    st.plotly_chart(fig, use_container_width=True)

with c2:
    all_skills = filtered["key_skills"].str.split(",").explode().str.strip()
    skill_counts = all_skills.value_counts().head(12).reset_index()
    skill_counts.columns = ["skill", "count"]
    fig = px.bar(skill_counts, x="count", y="skill", orientation="h", title="Most In-Demand Skills (by role coverage)")
    fig.update_layout(yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(fig, use_container_width=True)

c3, c4 = st.columns(2)

with c3:
    cat_counts = filtered["category"].value_counts().reset_index()
    cat_counts.columns = ["category", "count"]
    fig = px.pie(cat_counts, names="category", values="count", title="Roles by Category")
    st.plotly_chart(fig, use_container_width=True)

with c4:
    growth_counts = filtered["growth_outlook"].value_counts().reset_index()
    growth_counts.columns = ["growth_outlook", "count"]
    fig = px.bar(growth_counts, x="growth_outlook", y="count", title="Roles by Growth Outlook", color="growth_outlook")
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ---------------- Role Explorer ----------------
st.subheader("🔍 Role Explorer")
selected_role = st.selectbox("Select a role to see full details", options=filtered["role"].tolist())
if selected_role:
    row = filtered[filtered["role"] == selected_role].iloc[0]
    st.markdown(f"### {row['role']}")
    st.markdown(f"**Category:** {row['category']} &nbsp;&nbsp; | &nbsp;&nbsp; **Growth outlook:** {row['growth_outlook']}")
    st.markdown(f"**Fresher salary:** ₹{row['fresher_min_lpa']:.1f}–{row['fresher_max_lpa']:.1f} LPA")
    st.markdown(f"**Key skills:** {row['key_skills']}")
    st.markdown(f"**Notes:** {row['notes']}")
    st.markdown(f"**Source:** [{row['source_name']}]({row['source_url']})")

st.divider()
st.caption(
    "Data compiled and paraphrased from multiple public sources (see role table and market "
    "signals panel for citations). Salary figures are indicative ranges reported by third-party "
    "sources as of mid-2026, not guarantees — always cross-check current listings before making decisions."
)
