"""Single source of truth for analysis constants, paths and connection settings.

Every threshold used by the analysis lives here so that a reviewer can see (and change)
all design choices in one place. The dbt project mirrors the analysis window in
`warehouse/dbt_project.yml` vars; `tests/test_settings.py` asserts the two agree.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

# --- Paths -----------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
FIXTURES_DIR = DATA_DIR / "fixtures"
EXPORTS_DIR = DATA_DIR / "exports"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
INSIGHTS_DIR = REPORTS_DIR / "insights"
DOCS_DIR = PROJECT_ROOT / "docs"
WAREHOUSE_DIR = PROJECT_ROOT / "warehouse"

# --- Reproducibility -------------------------------------------------------------------
SEED = 42

# --- Analysis window -------------------------------------------------------------------
# Olist volume is tiny in 2016 and truncated after Aug 2018 (see docs/data_quality.md).
ANALYSIS_START = date(2017, 1, 1)
ANALYSIS_END = date(2018, 8, 31)

# --- Metric definitions (docs/metric_definitions.md) ----------------------------------
INVALID_ORDER_STATUSES = ("canceled", "unavailable")
REPEAT_WINDOWS_DAYS = (90, 180)
LOW_REVIEW_MAX_SCORE = 2  # review_score <= 2 counts as a low review

# Brazil bounding box used to drop bad geolocation rows (degrees).
BRAZIL_BBOX = {"lat_min": -33.75, "lat_max": 5.27, "lng_min": -73.99, "lng_max": -34.79}

# --- Experimentation -------------------------------------------------------------------
ALPHA = 0.05
POWER = 0.80
SRM_P_THRESHOLD = 0.001
N_SIMULATIONS = 1_000
AA_FPR_BOUNDS = (0.035, 0.065)

# --- Causal ----------------------------------------------------------------------------
PSM_CALIPER_SD = 0.2  # caliper = 0.2 x SD of logit(propensity)
SMD_BALANCE_TARGET = 0.1
N_BOOTSTRAP = 1_000


# --- Database --------------------------------------------------------------------------
@dataclass(frozen=True)
class DBSettings:
    host: str
    port: int
    user: str
    password: str
    dbname: str

    @property
    def sqlalchemy_url(self) -> str:
        return (
            f"postgresql+psycopg://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.dbname}"
        )


def db_settings() -> DBSettings:
    """Read Postgres connection settings from the environment (.env is loaded on import)."""
    return DBSettings(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        user=os.getenv("POSTGRES_USER", "marketplace"),
        password=os.getenv("POSTGRES_PASSWORD", ""),
        dbname=os.getenv("POSTGRES_DB", "marketplace"),
    )
