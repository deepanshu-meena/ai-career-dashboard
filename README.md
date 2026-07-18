# 2026 Tech Career Market Dashboard

An interactive dashboard that helps students figure out **what to learn next** — which tech roles are growing, what skills each one actually requires, and what fresher salary bands look like in India right now, with every claim traced back to a real, cited source.

**Workflow:** `Curated market research → Structured dataset → Interactive filtering → Auto-generated insights → Source-linked role explorer`

## Why this exists

Most "what skills should I learn" advice online is vague or outdated. This dashboard compiles current (2026) India-specific data on 12 in-demand tech roles — required skills, fresher salary ranges, and growth outlook — into one explorable tool, so a student can filter by category or salary range and immediately see which skills show up across multiple high-growth roles (i.e. worth prioritizing first).

Every data point is paraphrased from a real published source and cited — this is a research/analysis project, not a scraped or fabricated dataset.

## Demo

```bash
pip install -r requirements.txt
streamlit run app.py
```
Opens at `http://localhost:8501`.

## What's inside

- **Role explorer** — filter roles by category, growth outlook, and salary range; select any role to see its full skill list, salary band, and source link
- **Skill frequency chart** — shows which skills appear across the most roles (a rough "highest-leverage skill to learn" signal)
- **Market signal cards** — India-wide hiring stats (e.g. AI/ML hiring growth rate, projected 2026 AI job postings) with sources
- **Auto-generated insights** — computed findings like "highest fresher salary ceiling," "most accessible entry role," "most common skill" — recalculated live as filters change
- **Natural-language Q&A** — ask things like *"tell me about Data Analyst"* or *"highest paying role"* and get a grounded, cited answer

## How the data was built

`data/roles.csv` and `data/market_trends.csv` were compiled by researching multiple current India-focused tech hiring/salary reports (Naukri JobSpeak, foundit Insights Tracker, NASSCOM-cited figures, and career-guidance publications), then paraphrasing and structuring the findings into a clean dataset — each row cites its source. This is intentionally a **curated dataset**, not a live scrape, since salary/skill reporting from different portals is inconsistent in format and needs human judgment to reconcile into one comparable table.

## Tool stack

| Need | Tool | Why |
|---|---|---|
| Dashboard UI | Streamlit | Pure Python, fast to build and iterate |
| Data handling | Pandas | Filtering, grouping, skill-frequency analysis |
| Charts | Plotly | Interactive, hover-friendly |
| Insight generation | Custom rule-based engine (`src/career_insights.py`) | Fully transparent, every claim traceable to source data — no LLM hallucination risk |

## Responsible AI / data note

- All insights and Q&A answers are computed directly from the structured CSV data — no generative model invents numbers.
- Salary figures are **indicative ranges reported by third-party sources as of mid-2026**, not guarantees of any individual offer — always cross-check current listings before making career decisions.
- Every role and market-trend row includes a source name and link for verification.

## Project structure

```
ai-career-dashboard/
├── app.py                      # Streamlit dashboard
├── requirements.txt
├── data/
│   ├── roles.csv                # 12 curated tech roles: skills, salary, growth, sources
│   └── market_trends.csv        # India-wide hiring/growth statistics with sources
└── src/
    └── career_insights.py       # Insight generation + NL query engine
```

## Possible extensions

- Add a "skill gap checker" — user selects a target role, checks off skills they already have, and sees what's missing
- Refresh the dataset periodically and track how salary bands / growth outlook shift over time
- Add a resume-to-role matcher using the Resume Parser project
