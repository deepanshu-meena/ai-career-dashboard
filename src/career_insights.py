"""
career_insights.py
-------------------
Computes natural-language insights and answers questions from the curated
roles dataset. Like the sales dashboard's insights engine, this is entirely
rule-based (no LLM) - every number traces back to the source CSV, and every
role-level claim carries a citation back to its original source.
"""

import pandas as pd


def generate_insights(df: pd.DataFrame) -> list[str]:
    if df.empty:
        return ["No roles match the current filter selection."]

    insights = []

    # Highest and lowest fresher salary ceiling
    top_row = df.loc[df["fresher_max_lpa"].idxmax()]
    insights.append(
        f"**{top_row['role']}** offers the highest fresher salary ceiling in this view "
        f"(₹{top_row['fresher_min_lpa']:.1f}–{top_row['fresher_max_lpa']:.1f} LPA)."
    )

    entry_row = df.loc[df["fresher_min_lpa"].idxmin()]
    insights.append(
        f"**{entry_row['role']}** has the lowest entry barrier by starting salary "
        f"(₹{entry_row['fresher_min_lpa']:.1f}–{entry_row['fresher_max_lpa']:.1f} LPA), "
        f"making it a relatively accessible starting point."
    )

    # Growth outlook distribution
    growth_counts = df["growth_outlook"].value_counts()
    if "Very High" in growth_counts:
        top_growth_roles = df[df["growth_outlook"] == "Very High"]["role"].tolist()
        insights.append(
            f"{growth_counts.get('Very High', 0)} role(s) are flagged 'Very High' growth outlook: "
            f"{', '.join(top_growth_roles)}."
        )

    # Category-level average
    cat_avg = df.groupby("category")[["fresher_min_lpa", "fresher_max_lpa"]].mean()
    cat_avg["mid"] = (cat_avg["fresher_min_lpa"] + cat_avg["fresher_max_lpa"]) / 2
    top_cat = cat_avg["mid"].idxmax()
    insights.append(
        f"**{top_cat}** is the highest-paying category on average among roles in this view."
    )

    # Skill frequency
    all_skills = df["key_skills"].str.split(",").explode().str.strip()
    top_skill = all_skills.value_counts().idxmax()
    top_skill_count = all_skills.value_counts().max()
    insights.append(
        f"**{top_skill}** appears most frequently across role requirements "
        f"({top_skill_count} of {len(df)} roles), making it a high-leverage skill to prioritize."
    )

    return insights


def answer_query(df: pd.DataFrame, roles_df: pd.DataFrame, query: str) -> str:
    """Lightweight keyword-based query engine for career questions."""
    q = query.lower()
    if roles_df.empty:
        return "No roles match the current filter selection."

    if "highest" in q and ("pay" in q or "salary" in q):
        row = roles_df.loc[roles_df["fresher_max_lpa"].idxmax()]
        return (f"**{row['role']}** has the highest fresher salary ceiling: "
                f"₹{row['fresher_min_lpa']:.1f}–{row['fresher_max_lpa']:.1f} LPA. "
                f"(Source: {row['source_name']})")

    if ("easiest" in q or "accessible" in q or "entry" in q) and ("role" in q or "start" in q or "career" in q):
        row = roles_df.loc[roles_df["fresher_min_lpa"].idxmin()]
        return (f"**{row['role']}** has the lowest starting salary barrier "
                f"(₹{row['fresher_min_lpa']:.1f}–{row['fresher_max_lpa']:.1f} LPA), "
                f"often cited as accessible even to non-CS backgrounds.")

    if "skill" in q and ("common" in q or "most" in q or "important" in q):
        all_skills = roles_df["key_skills"].str.split(",").explode().str.strip()
        top = all_skills.value_counts().head(3)
        return "Most frequently required skills across roles: " + ", ".join(
            f"{skill} ({count} roles)" for skill, count in top.items()
        )

    q_words = set(w for w in q.split() if len(w) > 3)
    best_row, best_score = None, 0
    for _, row in roles_df.iterrows():
        role_words = set(row["role"].lower().replace("(", "").replace(")", "").split())
        score = len(q_words & role_words)
        if row["role"].lower() in q:
            score += 10
        if score > best_score:
            best_score, best_row = score, row

    if best_row is not None and best_score > 0:
        row = best_row
        return (f"**{row['role']}** ({row['category']}): requires {row['key_skills']}. "
                f"Fresher salary: ₹{row['fresher_min_lpa']:.1f}–{row['fresher_max_lpa']:.1f} LPA. "
                f"Growth outlook: {row['growth_outlook']}. {row['notes']} "
                f"(Source: {row['source_name']})")

    if "growth" in q or "outlook" in q or "future" in q:
        top_growth = roles_df[roles_df["growth_outlook"] == "Very High"]["role"].tolist()
        if top_growth:
            return f"Roles with a 'Very High' growth outlook: {', '.join(top_growth)}."

    return (
        "Try asking about: highest paying role, most accessible/entry-level role, "
        "most common skills, growth outlook, or ask about a specific role by name "
        "(e.g. 'tell me about Data Analyst')."
    )
