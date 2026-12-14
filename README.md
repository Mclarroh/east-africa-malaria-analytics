# East Africa Malaria Surveillance & Epidemiological Analytics

> **Status:** Live Streamlit dashboard deployed and tested. The dataset contains 200 country-year observations covering eight East African countries (2000–2024). Data-quality checks and the Kenya log-linear regression have been independently reproduced. Autocorrelation-robust confidence intervals remain under development. This is an independent research portfolio project, not an official University of Nairobi, CEMA, or WHO application.

> Status: Source code and tests prepared. A live dashboard URL should be added **only after deployment and verification**. This repository is an independent portfolio project, not an official University of Nairobi / CEMA or WHO application.

## Research question

How has estimated malaria incidence changed across selected East African countries, and how do national annual trends compare?

## Live app

**Live dashboard:** [Open the interactive malaria analytics dashboard](https://east-africa-malaria-analytics.streamlit.app/)

**Validation report:** [View data quality and statistical model validation](MALARIA_DATA_VALIDATION_REPORT.md)

## Project capabilities

- Downloads real public WHO-derived malaria incidence data, served through Our World in Data (primary) or World Bank (fallback).
- Validates country-year records and data types; rejects duplicate country-year pairs.
- Builds an interactive Plotly country-level map and cross-country comparisons.
- Provides annual historical trend charts and **exploratory** log-linear regression with annual percentage change and regression-based 95% confidence intervals.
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
5. Copy your real deployed app URL into the **Live app** section of this README and into your CV.

No API key or private medical record is required.

## Analytical method and limitations

For each country with at least five positive annual observations in the selected time period, fit ordinary least squares regression of `log(incidence)` on year. Annual percentage change is `100 * (exp(slope) - 1)`. The reported 95% interval is based on the OLS slope standard error. It **does not** include WHO's uncertainty intervals and may understate uncertainty under serial correlation. Rates are never summed across countries. A changing national estimated incidence rate does not identify a causal effect or a subnational outbreak. External versions of source data can be updated or revised.

## Repository structure

```text
app.py             # Public dashboard: charts, map and regression results
data_pipeline.py   # WHO-derived public data ingestion and validation
analytics.py       # Transparent exploratory rate-trend model
test_analytics.py  # Automated tests (synthetic fixtures)
requirements.txt   # Python dependencies
README.md          # Research question, methodology and reproducibility
.gitignore         # Exclude virtual environments and secrets
```

## Research ethics

Only public, country-level aggregate indicators are used. No private or identifiable health records are downloaded or retained. This is an exploratory educational dashboard, not a diagnostic or clinical decision support system.
