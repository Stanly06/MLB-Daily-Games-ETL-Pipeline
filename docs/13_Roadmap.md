# Roadmap and Improvements

## MLB Performance Intelligence Platform

Where the platform stands today, what to improve in what exists, and what new capabilities could be
built next. Items are ranked by **value ÷ effort** and tagged with the requirement they serve.

---

## 1. Current state (v2.3, November 2026)

| Area | Status |
|---|---|
| Ingestion | 6 MLB Stats API endpoints, incremental, SHA-256 dedup, backfill 2024–2026 |
| Lakehouse | Bronze → Silver (MERGE) → Gold, 20+ KPI objects, star schema |
| Quality | 14 checks, 90/90 reconciliation with official standings |
| ML | Win probability, 56.0 % accuracy on an unseen season (home-team baseline 52.9 %) |
| Automation | 13-task Lakeflow Job, CI deploy, 5 publishing attempts per day, off-season weekly schedule |
| Consumption | Bilingual 9-page web platform, Power BI model |
| Documentation | 13 documents, editable draw.io architecture (ES/EN) |

**Known limits:** Free Edition daily quota; Gold is fully recomputed each run; the web page is a single
~12 MB HTML file; no CI tests on pull requests; no roster status or injuries; model uses team-level
features only.

---

## 2. Improvements to what exists

| # | Improvement | Why | Effort | Priority |
|---|---|---|---|---|
| I-1 | **Incremental Gold** (recompute only seasons touched by the run) | Gold rebuilds 3 seasons every day; most of the compute and of the quota goes there | M | ⭐⭐⭐ |
| I-2 | **Retrain the model weekly, score daily** | Training every run adds compute without changing the model much | S | ⭐⭐⭐ |
| I-3 | **Split the web export** into one small JSON per page, loaded on demand | Faster first load (12 MB → < 1 MB), better on mobile | M | ⭐⭐⭐ |
| I-4 | **CI on pull requests**: `pytest` + `tests/local_run.py` on 3 sample days with a cached API fixture | Catch breaking changes before they reach the 05:31 deploy | S | ⭐⭐⭐ |
| I-5 | **Asset Bundle targets `dev` / `prod`** with separate catalogs | Test changes in Databricks without touching production tables | S | ⭐⭐ |
| I-6 | **Pipeline health page** (run duration, rows per task, DQ trend, freshness) from `metadata.*` | Shows operational maturity; spots slowdowns before they fail | S | ⭐⭐ |
| I-7 | **Model calibration monitoring** (weekly Brier and reliability curve stored in a table, alert on drift) | A model that silently degrades is worse than no model | S | ⭐⭐ |
| I-8 | **Schema-change alert**: flag new or missing JSON fields in Bronze | The API is undocumented; early warning instead of a broken Silver | S | ⭐⭐ |
| I-9 | **Liquid clustering** on the large facts (`fact_batting_game`, `fact_pitching_game`) by season and player | Faster player pages and Power BI refresh | S | ⭐ |
| I-10 | **Accessibility pass** on the web platform (contrast, keyboard navigation, chart text alternatives) | Wider audience; good practice for any public dashboard | S | ⭐ |

Effort: S = a few hours · M = one or two days · L = a week or more.

---

## 3. New capabilities

| # | Capability | What it answers | Source | Effort |
|---|---|---|---|---|
| N-1 | **Roster status and transactions** | Who is injured, traded or called up today | MLB Stats API `/transactions`, roster endpoints | M |
| N-2 | **Better win model**: confirmed lineups, starter recent form, bullpen fatigue, park and weather | Raise accuracy toward the 57–58 % of good public models | Lineups in `/game/{pk}/feed/live`; weather from a public API | M |
| N-3 | **Player projections** (rest-of-season OPS and ERA with regression to the mean) | "What should we expect from him the rest of the year?" | Existing Silver facts | M |
| N-4 | **Pitch-level data** (pitch type, velocity, location) | Pitch mix and velocity trends per pitcher | `/game/{pk}/feed/live` | L |
| N-5 | **Natural-language questions** with a Databricks Genie space or AI/BI dashboard on Gold | "How did Dominican pitchers do in September?" without SQL | Gold star schema | S |
| N-6 | **Daily e-mail or Telegram digest**: yesterday's results, Dominican players' lines, today's model picks | Content for followers; proves the data is fresh every day | Gold export | S |
| N-7 | **Spring training and World Baseball Classic** | Coverage outside the regular season | Same endpoints, other `gameType` values | S |
| N-8 | **Minor-league prospects** (Triple-A and Double-A) | Track Dominican prospects before they reach MLB | `sportId=11,12` | M |
| N-9 | **Public API of the Gold layer** (read-only JSON per team and player) | Let others build on the clean data | Static JSON on GitHub Pages | S |

---

## 4. Suggested sequence

| Release | Contents | Goal |
|---|---|---|
| **v2.4 — Efficiency** | I-1, I-2, I-4, I-8 | Lower daily compute, safer changes |
| **v2.5 — Experience** | I-3, I-6, I-10, N-6 | Faster site, visible health, daily digest |
| **v3.0 — Insight** | N-1, N-2, N-3, I-7 | Better predictions and projections |
| **v3.x — Depth** | N-4, N-5, N-8 | Pitch-level analysis, natural-language questions |

---

## 5. Ideas for the portfolio

- A **2-minute demo video** walking through the architecture and the live platform.
- A **"lessons learned" post**: the Danny Jansen edge case, the Free Edition quota, postponed games.
- A **GIF** at the top of the README showing the player page and the head-to-head view.
- Reuse the same architecture for another sport (NBA, soccer) to show the pattern is portable.
