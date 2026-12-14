# East Africa Malaria Surveillance & Epidemiological Analytics

**A reproducible, public-health data science portfolio project by Larry Onyango.**

> **Status:** Live dashboard deployed. The 200 country-year observations (2000–2024) and Kenya's log-linear model have been checked against an exported dataset. The dashboard now compares conventional OLS and Newey–West (HAC) confidence intervals and provides autocorrelation diagnostics. This is an independent portfolio, not an official University of Nairobi, CEMA, or WHO application.

## Research question

How has estimated malaria incidence changed across selected East African countries, and how do national annual trends compare?

## Live app

**Live dashboard:** [Explore the interactive malaria analytics dashboard](https://east-africa-malaria-analytics.streamlit.app/)

**Validation report:** [Read data and model validation](MALARIA_DATA_VALIDATION_REPORT.md)

## Project capabilities

- Downloads real public WHO-derived malaria incidence data, served through Our World in Data (primary) or World Bank (fallback).
- Validates country-year records and data types; rejects duplicate country-year pairs.
- Builds an interactive Plotly country-level map and cross-country comparisons.
- Provides historical trends and **exploratory** log-linear regression with annual percentage change.
- Compares conventional OLS 95% intervals with Newey–West (HAC) 95% intervals for slope uncertainty, configurable lags and Durbin–Watson diagnostics.
- Shows missing country/year coverage and permits exporting the cleaned data.
- Includes automated unit tests with **synthetic test fixtures only**.

## Why this is epidemiological analysis

The outcome, `incidence_per_1000`, represents **estimated new malaria cases per 1,000 population at risk per year**, not reported case counts or population-wide incidence. The analysis compares country trends in a public-health indicator. It does **not** estimate malaria transmission parameters, assess the causal effects of interventions, or predict outbreaks.

## Countries

Burundi, Ethiopia, Kenya, Rwanda, Somalia, South Sudan, Tanzania and Uganda, where data are available.

## Data provenance and responsible use

- **Original source:** World Health Organization Global Health Observatory (GHO), malaria incidence estimates.
- **Primary data distribution:** [Our World in Data malaria indicator](https://ourworldindata.org/grapher/incidence-of-malaria).
- **Fallback distribution:** [World Bank indicator SH.MLR.INCD.P3](https://data.worldbank.org/indicator/SH.MLR.INCD.P3).
- **Definition:** [WHO malaria incidence per 1,000 at-risk population](https://www.who.int/data/gho/data/indicators/indicator-details/GHO/malaria-incidence-%28per-1-000-population-at-risk%29).
- **Data retrieval:** Live API fetch at run time, cached within Streamlit for 24 hours. The app has no artificial sample data and does not bundle patient records.
- **Attribution:** WHO and source distributors retain their own credit and applicable data licensing terms.

## Reproduce locally on Windows

1. Install Python 3.12 and Git, if needed.
2. Open the repository folder in PowerShell.
3. Run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If you do not have Python 3.12, use `py -m venv .venv` and the same remaining commands.

## Deploy publicly (free tier)

1. Put these files in a **public** GitHub repository in your own account.
2. Open [share.streamlit.io](https://share.streamlit.io/) and sign in using GitHub.
3. Create an app, select repository `<your-username>/east-africa-malaria-analytics`, branch `main`, entrypoint `app.py`.
4. Deploy and test map, tabs, data retrieval and download.
5. Test the live app using the verified link above and check country selection, model results and CSV download.

No API key or private medical record is required.

## Analytical method and limitations

For each country with at least five positive annual observations in the selected period, fit an ordinary least squares (OLS) regression of `log(incidence)` on year. Annual percentage change (APC) = `100 * (exp(slope) - 1)`. The fitted trend remains an **exploratory association** rather than a causal or mechanistic epidemic model.

Both intervals describe uncertainty in the **slope of the fitted regression**, *not* uncertainty in the WHO's underlying estimates:

- **Conventional OLS:** Student-t confidence interval using the usual independent-error OLS covariance estimate.
- **Newey–West HAC:** Statsmodels' HAC covariance estimator using a Bartlett kernel, 3 lags by default (adjustable 1–4), a finite-sample correction, and a Student-t reference distribution with residual degrees of freedom. The slope and APC point estimates remain unchanged; only standard errors and intervals change.
- **Durbin–Watson:** An exploratory residual serial-correlation diagnostic. Low values may indicate positive serial correlation.

For Kenya in the downloaded 2000–2024 dataset (25 annual estimates), APC is approximately **−4.47%**; conventional OLS 95% CI **[−5.83%, −3.09%]** and HAC with 3 lags 95% CI **[−6.87%, −2.01%]**. The Durbin–Watson statistic is approximately **0.177**. These figures apply to this exported version of the dataset, and upstream revisions may change them.

**Important limitations:** HAC does not solve autocorrelation completely in a 25-year series, account for uncertainty in the original WHO incidence estimates, correct a nonlinear/misspecified trend, or support causal claims. Missing years should be considered because lags are measured across adjacent observations. National values cannot identify local outbreaks, forecast transmission or establish intervention impact. Rates are never summed across countries.

## Repository structure

```text
app.py             # Public dashboard: charts, map and regression results
data_pipeline.py   # WHO-derived public data ingestion and validation
analytics.py       # Log-linear OLS model, Newey–West HAC intervals and diagnostics
test_analytics.py  # Automated tests (synthetic fixtures)
requirements.txt   # Python dependencies
README.md          # Research question, methodology and reproducibility
MALARIA_DATA_VALIDATION_REPORT.md  # Data/model validation (existing in repo)
.gitignore         # Exclude virtual environments and secrets
```

## Research ethics

Only public, country-level aggregate indicators are used. No private or identifiable health records are downloaded or retained. This is an exploratory educational dashboard, not a diagnostic or clinical decision support system.
