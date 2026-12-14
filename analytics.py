"""Reproducible exploratory trends in WHO-derived annual malaria incidence.

Rates are estimated new cases per 1,000 people at risk, NOT case counts.
The Newey-West confidence interval is a sensitivity analysis, not a correction
for uncertainty in WHO estimates, nonlinear trends or omitted variables.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.stattools import durbin_watson


def annual_change_model(
    country_data: pd.DataFrame,
    start_year: int | None = None,
    hac_lags: int = 3,
) -> dict | None:
    """Estimate APC from log-linear OLS; compare conventional and HAC 95% CIs.

    Newey-West details (statsmodels): Bartlett kernel, ``maxlags=hac_lags``,
    finite-sample correction enabled and Student-t reference distribution
    with residual degrees of freedom (``use_t=True``).

    Assumes observations are sorted by year and, for a calendar-year lag
    interpretation, years should be consecutive. Gaps are reported separately.
    At least five positive annual incidence observations are required.
    """
    if not isinstance(hac_lags, int) or hac_lags < 1:
        raise ValueError("hac_lags must be a positive integer")

    data = country_data[["year", "incidence_per_1000"]].copy()
    data["year"] = pd.to_numeric(data["year"], errors="coerce")
    data["incidence_per_1000"] = pd.to_numeric(data["incidence_per_1000"], errors="coerce")
    if start_year is not None:
        data = data.loc[data["year"] >= start_year]
    data = data.dropna().sort_values("year")
    data = data.loc[data["incidence_per_1000"] > 0]

    if len(data) < 5 or data["year"].nunique() < 5:
        return None
    if data["year"].duplicated().any():
        raise ValueError("Duplicate year detected within country time series")

    years = data["year"].to_numpy(dtype=float)
    incidence = data["incidence_per_1000"].to_numpy(dtype=float)
    offset = years - years.min()
    design = sm.add_constant(offset, has_constant="add")
    fitted_ols = sm.OLS(np.log(incidence), design).fit()

    # Do not use a lag equal to or larger than the number of model residual df.
    effective_lags = min(hac_lags, len(data) - 2)
    fitted_hac = fitted_ols.get_robustcov_results(
        cov_type="HAC",
        maxlags=effective_lags,
        use_correction=True,
        use_t=True,
    )

    ols_lower, ols_upper = fitted_ols.conf_int(alpha=0.05)[1]
    hac_lower, hac_upper = fitted_hac.conf_int(alpha=0.05)[1]
    slope = float(fitted_ols.params[1])
    prediction = np.exp(fitted_ols.predict(design))
    gaps = int(np.count_nonzero(np.diff(years) != 1))

    return {
        "n": len(data),
        "first_year": int(years.min()),
        "last_year": int(years.max()),
        "apc": float(100 * np.expm1(slope)),
        # Backwards-compatible conventional OLS interval keys:
        "ci_low": float(100 * np.expm1(ols_lower)),
        "ci_high": float(100 * np.expm1(ols_upper)),
        # Newey-West HAC interval for the same OLS point estimate:
        "hac_ci_low": float(100 * np.expm1(hac_lower)),
        "hac_ci_high": float(100 * np.expm1(hac_upper)),
        "hac_lags": int(effective_lags),
        "durbin_watson": float(durbin_watson(fitted_ols.resid)),
        "year_gaps": gaps,
        "r_squared": float(fitted_ols.rsquared),
        "fitted": pd.DataFrame({
            "year": years.astype(int),
            "fitted_incidence": prediction,
        }),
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
