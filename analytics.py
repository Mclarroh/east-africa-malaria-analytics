"""Transparent exploratory epidemiological rate-trend analysis."""

import numpy as np
import pandas as pd
from scipy.stats import linregress, t


def annual_change_model(country_data: pd.DataFrame, start_year: int | None = None) -> dict | None:
    """Log-linear trend of annual incidence (not a causal or transmission model).

    The 95% CI is for the *regression slope* under standard OLS assumptions.
    It does NOT include uncertainty in WHO incidence estimates and may be too
    narrow with serially correlated observations.
    """
    data = country_data[["year", "incidence_per_1000"]].copy()
    if start_year is not None:
        data = data.loc[data["year"] >= start_year]
    data = data.dropna().sort_values("year")
    data = data.loc[data["incidence_per_1000"] > 0]
    if len(data) < 5 or data["year"].nunique() < 5:
        return None
    x = data["year"].to_numpy(dtype=float)
    y = data["incidence_per_1000"].to_numpy(dtype=float)
    x_offset = x - x.min()
    result = linregress(x_offset, np.log(y))
    critical = t.ppf(0.975, df=len(data) - 2)
    lower = float(result.slope - critical * result.stderr)
    upper = float(result.slope + critical * result.stderr)
    estimated = np.exp(result.intercept + result.slope * x_offset)
    return {
        "n": len(data),
        "first_year": int(x.min()),
        "last_year": int(x.max()),
        "apc": float(100 * np.expm1(result.slope)),
        "ci_low": float(100 * np.expm1(lower)),
        "ci_high": float(100 * np.expm1(upper)),
        "r_squared": float(result.rvalue ** 2),
        "fitted": pd.DataFrame({"year": x.astype(int), "fitted_incidence": estimated}),
    }


def most_recent_by_country(df: pd.DataFrame) -> pd.DataFrame:
    """Return each country's own last available point (years can differ)."""
    return (df.sort_values(["iso3", "year"])
            .groupby("iso3", as_index=False)
            .tail(1)
            .sort_values("incidence_per_1000", ascending=False))


def coverage_summary(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby(["country", "iso3"], as_index=False)
            .agg(first_year=("year", "min"), last_year=("year", "max"),
                 observations=("year", "nunique")))
