# Marketplace Seller Growth & Experimentation Analytics

> **Status: work in progress.** Phase 0 (scaffold) is done. The results section stays empty
> until code in this repo produces the numbers. No number here is estimated or illustrative.

## Problem

A two-sided marketplace grows only if new sellers start selling quickly, keep selling, and
buyers have good experiences with them. This project uses the public Olist Brazilian
e-commerce data (~100K orders, ~3K sellers, plus Olist's seller-acquisition marketing funnel)
to:

1. **Measure seller growth.** A PostgreSQL + dbt warehouse produces the seller acquisition
   funnel (MQL → closed deal → first sale → retained), monthly seller cohort retention, and a
   monthly KPI scorecard (GMV, sold items, active and new sellers, active-listings proxy).
2. **Experiment.** A reusable A/B testing framework (power and sample size, SRM, tests with
   confidence intervals, CUPED, multiple-testing correction, guardrails) is applied to a
   simulated seller-onboarding experiment. Its baselines come from the real data, and A/A and
   A/B simulations check that it works.
3. **Estimate causal effects.** Propensity score matching and difference-in-differences
   estimate how late deliveries affect review scores and 90-day repeat purchases.
4. **Communicate.** The project writes Tableau-ready exports and LLM insight summaries that are
   checked automatically so they contain only numbers taken from computed facts.

## Architecture

```mermaid
flowchart LR
    K[Kaggle CSVs] --> L[Python loader<br/>COPY]
    L --> R[(Postgres 16<br/>raw schema)]
    R --> D[dbt: staging → intermediate → marts]
    D --> E[experimentation/<br/>power, tests, simulation]
    D --> C[causal/<br/>PSM, DiD, event study]
    D --> X[exports/ CSV] --> T[Tableau Public]
    E --> RP[reports/]
    C --> RP
    RP --> LLM[llm_insights/<br/>grounded + verified]
```

## Results

_Not computed yet. Filled in Phase 7 only from code outputs; see `RESULTS.md`._

## How to run

Prerequisites: [uv](https://docs.astral.sh/uv/), Docker, `make`, and Kaggle API credentials
(`~/.kaggle/kaggle.json`).

```bash
make setup      # install deps, create .env from .env.example (then set POSTGRES_PASSWORD)
make db-up      # Postgres 16 on localhost:5433
make all        # download → load → dbt build → tests → experiment → causal → export → insights
make help       # list every target
```

Windows: run from Git Bash. If `make` is missing, install it with `winget install ezwinports.make`.

## Repository layout

| Path | Contents |
|---|---|
| `config/settings.py` | Analysis window, thresholds, seeds, paths |
| `scripts/` | Kaggle download and raw loader |
| `warehouse/` | dbt project (staging, intermediate, marts, tests) |
| `src/marketplace/` | Experimentation, causal and LLM-insight packages |
| `docs/` | Metric definitions, data quality, experiment design, causal methodology |
| `reports/` | Generated readouts, findings and figures |
| `tableau/` | Dashboard spec and screenshots |

## Limitations

_Documented as analysis proceeds (see `docs/data_quality.md` and `docs/causal_methodology.md`)._

## Data credit

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
and [Marketing Funnel by Olist](https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist),
licensed CC BY-NC-SA 4.0. Raw data is not redistributed in this repository.
