# Step-by-Step Guide

## MLB Performance Intelligence Platform — from zero to a live platform

This guide rebuilds the whole project in the order it runs: test it on your laptop, deploy it to
Databricks, load the history, automate it, then publish the web platform and the Power BI report.
Each step says **what to do**, **why**, and **how to check that it worked**.

<p align="center">
  <img src="architecture/architecture_en.png" width="900" alt="Architecture: MLB Stats API → ingestion → Databricks Lakehouse → web platform and Power BI"/>
</p>

| Phase | Steps | Time |
|---|---|---|
| A · Local | 1 – 3 | 20 min |
| B · Databricks | 4 – 8 | 30 min + 10 min backfill |
| C · Publishing | 9 – 11 | 30 min |
| D · Operating and extending | 12 – 14 | as needed |

---

## Phase A · Run it locally first

### Step 1 · Get the code and the tools

```bash
git clone https://github.com/Stanly06/MLB-Daily-Games-ETL-Pipeline.git
cd MLB-Daily-Games-ETL-Pipeline
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install pyspark==3.5.3 delta-spark==3.2.1 requests pandas pytest scikit-learn
```

You also need **Java 11 or 17** for local Spark (`java -version`).

**Why:** testing locally is free and fast; Databricks Free Edition has a daily usage quota.

### Step 2 · Look at the source

Open these URLs in a browser. They are the six endpoints the pipeline uses (public, no key):

| Endpoint | Example |
|---|---|
| Schedule | `https://statsapi.mlb.com/api/v1/schedule?sportId=1&date=2025-09-28` |
| Box score | `https://statsapi.mlb.com/api/v1/game/{gamePk}/boxscore` (take a `gamePk` from the schedule) |
| Player | `https://statsapi.mlb.com/api/v1/people/665742` |
| Teams | `https://statsapi.mlb.com/api/v1/teams?sportId=1&season=2025` |
| Venues | `https://statsapi.mlb.com/api/v1/venues?sportId=1` |
| Standings | `https://statsapi.mlb.com/api/v1/standings?leagueId=103,104&season=2025` |

**Why:** every modeling decision starts from what the JSON really looks like (postponed games
twice, players keyed as `"ID<playerId>"`, innings pitched as `"6.1"`). The findings are in
[03 · Data Source Assessment](03_Data_Source_Assessment.md).

### Step 3 · Test and run the whole pipeline on your machine

```bash
pytest tests/                                                    # 8 unit tests of the API helpers
python tests/local_run.py --start 2025-09-26 --end 2025-09-28    # whole pipeline on 3 days (~3 min)
python tests/local_run.py --backfill 2025                        # optional: a full season
```

`tests/local_run.py` executes the **same notebooks** that run in Databricks, on local Spark + Delta.
It only replaces `dbutils`, `display` and Unity Catalog names.

**Check:** the run ends with the data-quality summary and no `CRITICAL` failures.

---

## Phase B · Deploy to Databricks

### Step 4 · Create the workspace

1. Sign up for **Databricks Free Edition** (serverless, no credit card).
2. **Workspace → Create → Git folder** → paste the repository URL.

**Why a Git folder:** the job runs the notebooks from the folder, so the code in Databricks is always
the code in GitHub.

### Step 5 · Create the catalog, schemas and metadata tables

Run once, in order:

| Notebook | Creates |
|---|---|
| `src/setup/00_Create_Catalog_Schemas` | Catalog `mlb_intelligence`; schemas `bronze`, `silver`, `gold`, `metadata`, `quality`; Volumes for raw files, checkpoints and exports |
| `src/setup/01_Create_Metadata_Tables` | `metadata.pipeline_runs`, `extract_register`, `watermarks`; `quality.dq_results` |

**Check:** **Catalog** explorer shows `mlb_intelligence` with the five schemas.

### Step 6 · Create the jobs

Pick one option:

| Option | How |
|---|---|
| **Notebook (easiest)** | Run `src/setup/02_Deploy_Jobs`. It creates or updates the setup job and the daily job with your own session, and can start the backfill |
| **Asset Bundle (CLI)** | `databricks bundle deploy -t prod` (uses `databricks.yml` and `resources/mlb_jobs.yml`) |
| **UI** | **Jobs & Pipelines → Create → Job → ⋮ → Edit as JSON**, paste `resources/jobs/mlb_performance_daily.job.json`, fix the notebook paths |

**Check:** **Jobs & Pipelines** lists `mlb_performance_intelligence_daily` with 13 tasks.

### Step 7 · Load the history (backfill)

Job → **Run now with different parameters**:

| Parameter | Value |
|---|---|
| `mode` | `backfill` |
| `seasons` | `2024,2025,2026` |

About 7,400 games and 7,400 box scores, around 10 minutes. Already-landed responses are skipped by
their SHA-256, so a second backfill costs almost nothing.

### Step 8 · Verify the numbers

```sql
-- every task of the last run
SELECT task, status, records_processed, duration_seconds, message
FROM mlb_intelligence.metadata.pipeline_runs
ORDER BY started_at DESC LIMIT 20;

-- data quality: all CRITICAL checks must pass
SELECT check_id, check_name, severity, status, failed_rows, details
FROM mlb_intelligence.quality.dq_results
WHERE checked_at = (SELECT max(checked_at) FROM mlb_intelligence.quality.dq_results);
```

**Check:** DQ-013 shows **90 / 90** team-seasons matching official MLB standings (wins, losses, runs
scored, runs allowed). The 14 checks are explained in [08 · Data Quality](08_Data_Quality_and_Validation.md).

---

## Phase C · Publish

### Step 9 · Automate the daily run

The daily job is scheduled at **06:07 America/Santo_Domingo**, after West Coast night games end,
with e-mail alerts on failure or when a run lasts more than one hour. In the off-season (5 Nov – 14 Mar)
the deploy script switches it to **Mondays only** to stay inside the Free Edition quota.

### Step 10 · Build the web platform

```bash
# the last task of the job writes /Volumes/mlb_intelligence/gold/exports/mlb_web_data.json
python web/build.py mlb_web_data.json        # -> web/dist/index.html (self-contained)
```

Open `web/dist/index.html`: league, teams, players, head-to-head, leaders, countries, schedule,
predictions and quality, in Spanish and English.

**Continuous publishing** (GitHub Actions, in the portfolio repository):

| Workflow | Schedule (Santo Domingo) | Job |
|---|---|---|
| `deploy-mlb-databricks.yml` | 05:31 | Pull the Git folder to `main`, update both jobs ([`scripts/databricks_deploy.py`](../scripts/databricks_deploy.py)) |
| `refresh-mlb-platform.yml` | 07:41 · 09:41 · 11:41 · 14:41 · 18:41 | Download the export, validate it (fresh, complete, no critical DQ failure), rebuild and publish only if it changed |

Secrets `DATABRICKS_HOST` and `DATABRICKS_TOKEN` live in the repository settings, never in the code.

### Step 11 · Connect Power BI

Follow [`powerbi/README.md`](../powerbi/README.md): SQL warehouse connection details → **Get data →
Azure Databricks** → **Import** → load the Gold star schema → paste the measures from
[`measures.dax`](../powerbi/measures.dax) → apply the theme.

---

## Phase D · Operate and extend

### Step 12 · Daily operation

Nothing to do when everything is green. The [Operations Runbook](10_Operations_Runbook.md) covers what
to do when a task fails, when Databricks answers `RESOURCE_EXHAUSTED`, or when a GitHub secret expires.

### Step 13 · Add a new KPI

1. Add the definition to the [KPI Catalog](02_KPI_Catalog.md) (business question, formula, grain).
2. Compute it in the right Gold notebook (`src/gold/0X_*`), reading from Silver only.
3. Add a data-quality check if the number can be reconciled (`src/quality/01_Data_Quality_Checks`).
4. Document the column in the [Data Dictionary](05_Data_Dictionary.md).
5. Run `tests/local_run.py` on a few days, then push. The 05:31 deploy picks it up.
6. If the web platform should show it, add it to `src/exports/01_Web_Platform_Export` and `web/template.html`.

### Step 14 · Add a new season or reload

| Need | Parameters |
|---|---|
| New season history | `mode=backfill`, `seasons=<year>` |
| Rebuild Silver/Gold from Bronze after a schema change | `mode=backfill`, `full_refresh=true` |
| A date range only | `start_date`, `end_date` |

---

Next: [13 · Roadmap and Improvements](13_Roadmap.md).
