# Single entry point. Run from Git Bash / Linux / macOS.
# On Windows without make: `winget install ezwinports.make`, or run the commands below directly.

-include .env
export

UV       ?= uv
DBT_ARGS  = --project-dir warehouse --profiles-dir warehouse

.PHONY: help setup db-up db-down download load load-fixtures dbt dbt-docs lint format \
        test test-all experiment causal export insights all

help: ## List targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

setup: ## Install Python deps (uv) and create .env from the example if missing
	@test -f .env || (cp .env.example .env && echo "Created .env from .env.example - edit POSTGRES_PASSWORD")
	$(UV) sync --all-extras

db-up: ## Start Postgres 16 and wait until healthy
	docker compose up -d --wait

db-down: ## Stop Postgres (data volume is kept)
	docker compose down

download: ## Download both Olist datasets from Kaggle into data/raw
	$(UV) run python scripts/download_data.py

load: ## Load data/raw CSVs into the raw schema
	$(UV) run python scripts/load_raw.py --source data/raw

load-fixtures: ## Load the small synthetic fixtures (used by CI)
	$(UV) run python scripts/load_raw.py --source data/fixtures

dbt: ## Build and test all dbt models
	$(UV) run dbt build $(DBT_ARGS)

dbt-docs: ## Generate dbt docs + lineage
	$(UV) run dbt docs generate $(DBT_ARGS)

lint: ## Ruff lint + format check
	$(UV) run ruff check .
	$(UV) run ruff format --check .

format: ## Auto-format with ruff
	$(UV) run ruff check --fix .
	$(UV) run ruff format .

test: ## Unit tests (no database needed)
	$(UV) run pytest -m "not db"

test-all: ## All tests, including ones that query the loaded warehouse
	$(UV) run pytest

experiment: ## Power analysis, A/A + A/B validation, experiment readout
	$(UV) run python -m marketplace.experimentation.readout

causal: ## PSM + DiD analyses and causal findings report
	$(UV) run python -m marketplace.causal.psm
	$(UV) run python -m marketplace.causal.did

export: ## Export marts to data/exports for Tableau
	$(UV) run python -m marketplace.export

insights: ## Build facts JSON, generate LLM summary, verify numbers
	$(UV) run python -m marketplace.llm_insights.summarize

all: db-up download load dbt test experiment causal export insights ## Full pipeline from a fresh clone
