"""East Africa Malaria Surveillance & Epidemiological Analytics.

Run locally: streamlit run app.py
Deploy on Streamlit Community Cloud with entrypoint app.py.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from analytics import annual_change_model, coverage_summary, most_recent_by_country
from data_pipeline import load_live_data

st.set_page_config(
    page_title="East Africa Malaria Analytics",
    page_icon="🦟",
    layout="wide",
)


@st.cache_data(ttl=60 * 60 * 24, show_spinner="Retrieving WHO-derived malaria incidence data…")
def get_data() -> tuple[pd.DataFrame, str]:
    return load_live_data()


st.title("East Africa Malaria Surveillance & Epidemiological Analytics")
st.caption("Research portfolio | WHO malaria incidence estimates | Public, country-level annual data")
st.info(
    "**Indicator:** Estimated new malaria cases per 1,000 people at risk per year. "
    "This is NOT a countrywide population incidence rate or a direct count of reported cases."
)

try:
    df, source_name = get_data()
except Exception as exc:
    st.error("Unable to retrieve public malaria data from both sources. Check network access or try again.")
    st.code(str(exc))
    st.markdown("[Open the source dataset](https://ourworldindata.org/grapher/incidence-of-malaria)")
    st.stop()

available = sorted(df["country"].unique())
st.sidebar.header("Explore the data")
selection = st.sidebar.selectbox("Country for trend model", available, index=available.index("Kenya") if "Kenya" in available else 0)
years = sorted(df["year"].unique().tolist())
year = st.sidebar.selectbox("Year for regional comparison", years, index=len(years) - 1)
start = st.sidebar.selectbox(
    "Start year for trend regression",
    sorted([x for x in years if x >= 2000 and x <= max(years) - 4]),
    index=0,
)
hac_lags = st.sidebar.slider(
    "Newey–West max lag (years)", min_value=1, max_value=4, value=3, step=1,
    help="Choose lag length for the HAC confidence interval; lag 3 is the prespecified default.",
)
st.sidebar.caption(f"Retrieved from: {source_name}. Cached for 24 hours; newest year depends on source release.")

latest = most_recent_by_country(df)
selected_year = df[df["year"] == year]
col1, col2, col3, col4 = st.columns(4)
col1.metric("Countries with observations", int(df["country"].nunique()))
col2.metric("Latest year in source", int(df["year"].max()))
col3.metric("Country-year observations", f"{len(df):,}")
col4.metric(f"Countries observed in {year}", len(selected_year))

tab1, tab2, tab3 = st.tabs(["Regional comparisons", "Country trends & modelling", "Data quality & methods"])
with tab1:
    st.subheader(f"Estimated malaria incidence in {year}")
    left, right = st.columns([1.1, 1])
    with left:
        if selected_year.empty:
            st.warning("No observations for this year.")
        else:
            fig_map = px.choropleth(
                selected_year, locations="iso3", color="incidence_per_1000",
                hover_name="country", locationmode="ISO-3", scope="africa",
                color_continuous_scale="YlOrRd",
                labels={"incidence_per_1000": "Cases / 1,000 at risk"},
                title="Country comparison (selected East African countries)",
            )
            fig_map.update_layout(height=485, margin=dict(l=0, r=0, t=50, b=0))
            st.plotly_chart(fig_map, use_container_width=True)
    with right:
        fig_bar = px.bar(
            selected_year.sort_values("incidence_per_1000"),
            x="incidence_per_1000", y="country", orientation="h",
            labels={"incidence_per_1000": "Estimated new cases per 1,000 at risk", "country": "Country"},
            title="Comparison of estimated incidence rates", text_auto=".1f",
        )
        fig_bar.update_layout(height=485, margin=dict(l=0, r=0, t=50, b=0))
        st.plotly_chart(fig_bar, use_container_width=True)
    st.caption("These are national estimates; country subdivisions and local outbreaks cannot be inferred from the map.")
    st.subheader("Most recent available estimates by country")
    st.caption("Each country's latest observed year is shown; years may differ, so use the year selector for strict same-year comparisons.")
    view = latest[["country", "year", "incidence_per_1000"]].rename(columns={
        "country": "Country", "year": "Last year", "incidence_per_1000": "Incidence / 1,000 at risk"
    })
    st.dataframe(view, use_container_width=True, hide_index=True)

with tab2:
    country_df = df[df["country"] == selection].copy()
    st.subheader(f"Historical incidence: {selection}")
    model = annual_change_model(country_df, start_year=int(start), hac_lags=hac_lags)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=country_df["year"], y=country_df["incidence_per_1000"],
        mode="lines+markers", name="WHO-derived estimates",
    ))
    if model is not None:
        fig.add_trace(go.Scatter(
            x=model["fitted"]["year"], y=model["fitted"]["fitted_incidence"],
            mode="lines", name="Exploratory log-linear fit", line=dict(dash="dash"),
        ))
    fig.update_layout(
        xaxis_title="Year", yaxis_title="Estimated new cases per 1,000 population at risk",
        height=440, legend=dict(orientation="h"),
    )
    st.plotly_chart(fig, use_container_width=True)
    if model is None:
        st.warning("At least five positive annual observations are needed to estimate a log-linear trend.")
    else:
        a, b, c = st.columns(3)
        a.metric("Estimated annual percentage change", f"{model['apc']:+.2f}%")
        b.metric("95% Newey–West CI (lower)", f"{model['hac_ci_low']:+.2f}%")
        c.metric("95% Newey–West CI (upper)", f"{model['hac_ci_high']:+.2f}%")
        st.caption(
            f"HAC/Newey–West: {model['hac_lags']} lags, Bartlett kernel, small-sample "
            "correction and t reference distribution. The point estimate is unchanged."
        )
        st.subheader("Confidence interval comparison")
        compare = pd.DataFrame([
            {"Method": "Conventional OLS", "APC (%)": model["apc"],
             "95% lower (%)": model["ci_low"], "95% upper (%)": model["ci_high"]},
            {"Method": f"Newey–West HAC ({model['hac_lags']} lags)",
             "APC (%)": model["apc"], "95% lower (%)": model["hac_ci_low"],
             "95% upper (%)": model["hac_ci_high"]},
        ])
        st.dataframe(compare.style.format({
            "APC (%)": "{:+.2f}", "95% lower (%)": "{:+.2f}",
            "95% upper (%)": "{:+.2f}",
        }), use_container_width=True, hide_index=True)
        d1, d2, d3 = st.columns(3)
        d1.metric("Durbin–Watson", f"{model['durbin_watson']:.3f}")
        d2.metric("Descriptive R²", f"{model['r_squared']:.2f}")
        d3.metric("Annual observations", str(model["n"]))
        if model["durbin_watson"] < 1.0:
            st.warning("Low Durbin–Watson statistic suggests potential positive "
                       "residual autocorrelation. Compare conventional and HAC intervals.")
        if model["year_gaps"]:
            st.warning(
                f"There are {model['year_gaps']} gaps in this country's year sequence. "
                "HAC lags are measured in adjacent observations rather than calendar years."
            )
        direction = "declining" if model["apc"] < 0 else "increasing" if model["apc"] > 0 else "flat"
        st.write(
            f"**Interpretation:** Over {model['first_year']}–{model['last_year']}, "
            f"the fitted average yearly incidence trend was {direction} "
            f"({model['apc']:+.2f}% per year). This is a *descriptive trend*, "
            "not evidence that an intervention caused the change."
        )
        st.caption(
            "Newey–West adjusts the slope's estimated sampling uncertainty for "
            "heteroskedasticity and autocorrelation up to the chosen lag. "
            "It does NOT incorporate WHO's underlying indicator-estimate uncertainty, "
            "resolve trend misspecification, or establish any intervention effect. "
            "With a short annual series, inference remains exploratory."
        )

with tab3:
    st.subheader("Source, definitions and reproducibility")
    st.markdown(
        "- **Underlying indicator:** WHO Global Health Observatory malaria incidence estimate, "
        "via World Bank / Our World in Data.\n"
        "- **Units:** Estimated new cases per 1,000 population *at risk*, annually.\n"
        "- **Geography:** Eight selected East African countries, country-level only.\n"
        "- **Data handling:** Drop missing, negative and nonnumeric incidence values; reject duplicate "
        "country-year rows; never sum incidence rates.\n"
        "- **Modelling:** Log-linear OLS point estimate with conventional and Newey–West "
        "(HAC) 95% intervals, a selectable lag length, and Durbin–Watson diagnostic; "
        "no causal identification or malaria transmission dynamics inferred.\n"
        "- **Limitations:** National averages mask subnational outbreaks; estimates may be revised; "
        "reporting and modelling practices may vary; correlation is not causation.\n"
        "- **Privacy:** Aggregated public health data only; no patient-level records."
    )
    st.dataframe(coverage_summary(df), use_container_width=True, hide_index=True)
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download cleaned data (CSV)", csv_bytes, "east_africa_malaria_cleaned.csv", "text/csv")
    st.markdown("**Source references**")
    st.markdown(
        "[WHO malaria incidence definition](https://www.who.int/data/gho/data/indicators/indicator-details/GHO/malaria-incidence-%28per-1-000-population-at-risk%29)  \n"
        "[Our World in Data chart and source](https://ourworldindata.org/grapher/incidence-of-malaria)  \n"
        "[World Bank indicator SH.MLR.INCD.P3](https://data.worldbank.org/indicator/SH.MLR.INCD.P3)"
    )

st.divider()
st.caption("Portfolio demonstration by Larry Onyango • Source data remain attributed to their original providers. Not a clinical decision-support tool.")
