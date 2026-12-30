# Project Documentation

*English · [Español](es/README.md)*

Business, data, architecture and operations documentation of the **MLB Performance Intelligence Platform**,
in the order the project was built: from the business problem to the automated platform.

<p align="center"><img src="architecture/architecture_en.png" width="860" alt="Architecture diagram"/></p>

Architecture: [English PNG](architecture/architecture_en.png) · [Spanish PNG](architecture/architecture_es.png) ·
editable sources [`architecture_en.drawio`](architecture/architecture_en.drawio) / [`architecture_es.drawio`](architecture/architecture_es.drawio) (open in [diagrams.net](https://app.diagrams.net)).

| # | Document | What it answers | Status |
|---|---|---|---|
| 01 | [Business Requirements Document](01_Business_Requirements_Document.md) | Problem, users, business questions, scope, requirements, success criteria | Complete, v2.1 |
| 02 | [KPI Catalog](02_KPI_Catalog.md) | Every KPI with its formula, Gold table and column | Complete |
| 03 | [Data Source Assessment](03_Data_Source_Assessment.md) | MLB Stats API endpoints, profiling findings and the decisions they drove | Complete |
| 04 | [Data Model & Architecture](04_Data_Model.md) | Medallion layers, star schema, incremental strategy, orchestration | Complete |
| 05 | [Data Dictionary](05_Data_Dictionary.md) | Every table and view, column by column, with grain and the notebook that builds it | Complete |
| 06 | [Pipeline & Notebooks Guide](06_Pipeline_and_Notebooks.md) | The 13-task job and what each notebook reads, does and writes | Complete |
| 07 | [Architecture Decisions](07_Architecture_Decisions.md) | Why the pipeline is built this way (12 ADRs) | Complete |
| 08 | [Data Quality & Validation](08_Data_Quality_and_Validation.md) | 14 automatic checks and the reconciliation with official MLB figures | Complete, figures of 28 Dec 2026 |
| 09 | [Win-Probability Model](09_Win_Probability_Model.md) | Features, results on an unseen season, calibration, limits | Complete, full 2026 season |
| 10 | [Operations Runbook](10_Operations_Runbook.md) | Daily automation, safeguards, key dates, what to do when something fails | Complete |
| 11 | [Project Journey & Changelog](11_Project_Journey.md) | From v1 to v2.3.2 and the lessons learned | Complete |
| 12 | [Step-by-Step Guide](12_Step_by_Step_Guide.md) | Rebuild everything: local test → Databricks → backfill → automation → web and Power BI | Complete |
| 13 | [Roadmap & Improvements](13_Roadmap.md) | Dated to-do items, what to improve, what to build next, in which order | Living document |

Related: [Power BI assets](../powerbi/README.md) · [Web platform](../web/README.md) ·
[Live platform](https://stanly06.github.io/mlb-intelligence/) · [15-minute video (Spanish)](https://youtu.be/9-r3s-l7B14)

## Suggested reading paths

| If you are… | Read |
|---|---|
| A recruiter or manager (5 minutes) | Repository README → architecture diagram → 01 → 11 |
| A data analyst | 02 → 05 → 08 |
| A data engineer | 04 → 06 → 07 → 10 → 12 |
| Someone who wants to run it | 12 → 10 |
| A data scientist | 09 → 06 (features notebook) |
