"""Tests use clearly synthetic fixtures; no fabricated data appear in the dashboard."""

import numpy as np
import pandas as pd
import pytest

from analytics import annual_change_model, coverage_summary, most_recent_by_country
from data_pipeline import standardize_data, from_owid_csv, from_world_bank_json


def demo_rows():
    return pd.DataFrame({
        "country": ["Kenya"] * 8,
        "iso3": ["KEN"] * 8,
        "year": list(range(2015, 2023)),
        "incidence_per_1000": [100 * (0.95 ** i) for i in range(8)],
    })


def test_clean_data_is_country_year_unique():
    df = standardize_data(demo_rows())
    assert len(df) == 8
    assert df["year"].dtype.kind in "iu"
    assert df["country"].unique().tolist() == ["Kenya"]


def test_reject_duplicate_country_year():
    bad = pd.concat([demo_rows(), demo_rows().iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="Duplicate"):
        standardize_data(bad)


def test_missing_and_negative_incidence_removed():
    bad = demo_rows()
    bad.loc[0, "incidence_per_1000"] = -10
    bad.loc[1, "incidence_per_1000"] = np.nan
    assert len(standardize_data(bad)) == 6


def test_log_linear_trend_recovers_decline():
    model = annual_change_model(standardize_data(demo_rows()))
    assert model is not None
    assert model["apc"] == pytest.approx(-5.0, abs=0.001)
    assert model["r_squared"] == pytest.approx(1, abs=1e-9)


def test_requires_five_annual_points():
    assert annual_change_model(demo_rows().iloc[:4]) is None


def test_latest_and_coverage():
    df = standardize_data(demo_rows())
    assert int(most_recent_by_country(df).iloc[0]["year"]) == 2022
    assert int(coverage_summary(df).iloc[0]["observations"]) == 8


def test_owid_parser():
    content = b"Entity,Code,Year,malaria_incidence\nKenya,KEN,2022,88.5\nUganda,UGA,2022,152.3\n"
    df = from_owid_csv(content)
    assert set(df["iso3"]) == {"KEN", "UGA"}


def test_world_bank_parser():
    payload = [{"page": 1}, [{
        "country": {"value": "Kenya"}, "countryiso3code": "KEN", "date": "2022", "value": 88.5,
    }]]
    df = from_world_bank_json(payload)
    assert float(df.iloc[0]["incidence_per_1000"]) == 88.5
