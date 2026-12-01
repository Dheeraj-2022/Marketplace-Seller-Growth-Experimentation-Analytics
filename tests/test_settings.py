"""Guards on the central configuration."""

from datetime import date

import yaml

from config import settings


def test_analysis_window_is_ordered() -> None:
    assert settings.ANALYSIS_START < settings.ANALYSIS_END


def test_dbt_vars_match_python_settings() -> None:
    """The analysis window is declared twice (Python + dbt); they must never drift."""
    project = yaml.safe_load((settings.WAREHOUSE_DIR / "dbt_project.yml").read_text())
    dbt_vars = project["vars"]
    assert date.fromisoformat(dbt_vars["analysis_start"]) == settings.ANALYSIS_START
    assert date.fromisoformat(dbt_vars["analysis_end"]) == settings.ANALYSIS_END


def test_brazil_bbox_is_sane() -> None:
    bbox = settings.BRAZIL_BBOX
    assert bbox["lat_min"] < bbox["lat_max"]
    assert bbox["lng_min"] < bbox["lng_max"]


def test_sqlalchemy_url_uses_psycopg3() -> None:
    db = settings.DBSettings(host="h", port=1, user="u", password="p", dbname="d")
    assert db.sqlalchemy_url == "postgresql+psycopg://u:p@h:1/d"


def test_stat_constants_in_range() -> None:
    assert 0 < settings.ALPHA < 1
    assert 0 < settings.POWER < 1
    lo, hi = settings.AA_FPR_BOUNDS
    assert lo < settings.ALPHA < hi
