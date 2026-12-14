# East Africa Malaria Analytics — Data and Model Validation

**Prepared:** 14 December 2026  
**Project:** [Source repository](https://github.com/Mclarroh/east-africa-malaria-analytics) · [Live application](https://east-africa-malaria-analytics.streamlit.app/)  
**Dataset examined:** `east_africa_malaria_cleaned.csv` (exported from the project's Streamlit data-quality tab).  
**Indicator:** Estimated annual new malaria cases per 1,000 population *at risk*, not total reported case counts.  
**Data source as reported by the app:** WHO-derived malaria incidence series distributed by Our World in Data / World Bank indicator `SH.MLR.INCD.P3`.

## 1. Structural data-quality checks

| Check | Finding |
|---|---|
| Records | 200 |
| Columns | `country`, `iso3`, `year`, `incidence_per_1000` |
| Countries | 8 |
| Year coverage | 2000–2024 (25 years) |
| Records per country | 25 each |
| Missing fields / values | None |
| Duplicate country-year keys | None |
| Missing combinations for the selected countries and 2000–2024 | None |
| Negative, zero, or non-finite incidence values | None |
| Country to ISO-3 mappings | Internally consistent |
| Observed incidence range | 33.61–711.44 cases per 1,000 people at risk |

The highest value in this export is Rwanda, 2017 (711.44). A high estimated rate is **not** inherently a data-entry error; do not discard it without source and methodological checks. The lowest is Ethiopia, 2019 (33.61).

## 2. Country endpoint comparisons (descriptive only)

| Country | 2000 incidence | 2024 incidence | Change from 2000 to 2024 |
|---|---:|---:|---:|
| Burundi | 427.48 | 314.90 | −26.34% |
| Ethiopia | 189.18 | 138.50 | −26.79% |
| Kenya | 220.26 | 74.17 | −66.33% |
| Rwanda | 180.43 | 77.14 | −57.25% |
| Somalia | 133.15 | 53.28 | −59.98% |
| South Sudan | 344.59 | 254.08 | −26.27% |
| Tanzania | 334.61 | 136.73 | −59.14% |
| Uganda | 482.77 | 264.23 | −45.27% |

Endpoint changes do **not** equal annual regression trend estimates and do not establish the effects of interventions.

## 3. Independent Kenya regression replication

Re-estimated a log-linear OLS trend using the 25 Kenyan observations, with year centred at 2000:

`log(incidence_per_1000) = intercept + slope × (year − 2000) + error`

Annual percentage change is `100 × (exp(slope) − 1)`.

| Statistic | Independently reproduced |
|---|---:|
| Observations | 25 |
| Estimated slope (log units/year) | −0.04572111 |
| OLS slope standard error | 0.00693945 |
| Annual percentage change | −4.4692% |
| Conventional 95% CI, annual percentage change | −5.8307% to −3.0879% |
| R-squared (log outcome) | 0.6537 |

These values match the app's published display after rounding: **−4.47%**, **−5.83%**, **−3.09%**, and **R² = 0.65**.

## 4. Important inferential limitation: serial correlation

The Kenya model's residuals are strongly correlated across adjacent years:

- Durbin–Watson diagnostic: **0.177** (values near 2 indicate little first-order autocorrelation).
- Lag-one sample residual correlation: **0.908**.

This means the conventional OLS confidence interval shown in the initial dashboard is likely too narrow. The fitted point estimate remains −4.47% annually, but standard independent-error inference should not be described as statistically validated.

**Illustrative robustness check (not yet implemented in the dashboard):** A Newey–West/HAC covariance estimate using a three-year lag, small-sample scaling and a t(23) critical value yields an annual percentage-change CI of approximately **−6.87% to −2.01%**. This is conditional on the specified trend model and lag selection and does not capture the WHO estimate's uncertainty or guarantee valid time-series inference.

**Recommended enhancement:** Add HAC-robust intervals, show the selected lag, and clearly label both the conventional and robust confidence intervals. Consider sensitivity to trend-start year and nonlinear periods before drawing substantive conclusions.

## 5. Provenance and cautions

- World Bank indicator definition: https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SH.MLR.INCD.P3
- Kenya World Bank series: https://data.worldbank.org/indicator/SH.MLR.INCD.P3?locations=KE
- WHO indicator metadata: https://www.who.int/data/gho/indicator-metadata-registry/imr-details/4670
- WHO malaria report data explorer: https://www.who.int/teams/global-malaria-programme/world-malaria-report-data-explorer
- Live app: https://east-africa-malaria-analytics.streamlit.app/

World Bank currently presents the 2024 Kenya value rounded to **74.2**, consistent with the CSV's **74.17**. This spot-check is not a row-by-row upstream verification of all 200 observations. The 2026 WHO malaria report data explorer also offers data through 2025; therefore, **2024 is the latest year in this particular downloaded indicator series, not necessarily the latest available WHO estimate**.

WHO malaria incidence values are estimates, may be revised between releases, and should not be treated as patient-level records. The app's analysis is descriptive. It does **not** infer transmission parameters, identify local outbreaks or estimate causal intervention effects.

## 6. Validation conclusion

**Pass:** File integrity, selected country-year coverage, field completeness, duplicate checks, and independent replication of the Kenya OLS point estimate and conventional confidence interval.

**Needs methodological improvement:** Show autocorrelation-aware sensitivity analysis before presenting confidence intervals as reliable inference. External source values have been only spot-checked, not comprehensively reconciled.

*This validation documents analytical checks on the supplied export; it is not a certified audit or an endorsement from the WHO, the World Bank, CEMA, or the University of Nairobi.*
