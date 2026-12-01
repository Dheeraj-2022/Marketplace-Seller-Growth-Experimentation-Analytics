"""Database helpers: one engine factory and a convenience query-to-DataFrame function."""

from __future__ import annotations

from functools import lru_cache

import pandas as pd
from sqlalchemy import Engine, create_engine, text

from config.settings import db_settings


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return a cached SQLAlchemy engine for the project Postgres (psycopg 3 driver)."""
    return create_engine(db_settings().sqlalchemy_url, pool_pre_ping=True)


def read_sql(query: str, params: dict | None = None) -> pd.DataFrame:
    """Run a SQL query and return the result as a DataFrame."""
    with get_engine().connect() as conn:
        return pd.read_sql(text(query), conn, params=params)
