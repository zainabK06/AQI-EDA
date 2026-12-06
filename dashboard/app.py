from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="India Air Quality Explorer",
    page_icon="🌫️",
    layout="wide",
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "city_day_cleaned.csv"

CITY_ORDER = ["Bengaluru", "Chennai", "Delhi", "Hyderabad", "Lucknow"]
SEASON_ORDER = ["Winter", "Summer", "Monsoon", "Post-Monsoon"]
AQI_BUCKET_ORDER = [
    "Good",
    "Satisfactory",
    "Moderate",
    "Poor",
    "Very Poor",
    "Severe",
]
AQI_BUCKET_COLOURS = {
    "Good": "#2E8B57",
    "Satisfactory": "#A8D08D",
    "Moderate": "#FFD966",
    "Poor": "#F4B183",
    "Very Poor": "#E06666",
    "Severe": "#C00000",
}
MONTH_TICKS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    """Load the processed Phase 1 data and restore date-aware fields."""
    data = pd.read_csv(path, parse_dates=["Date"])

    required_columns = {"City", "Date", "AQI", "AQI_Bucket"}
    missing_columns = required_columns - set(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"The processed file is missing: {missing}")

    data["AQI"] = pd.to_numeric(data["AQI"], errors="coerce")
    data["Year"] = data["Date"].dt.year
    data["Month"] = data["Date"].dt.month
    data["Month_Name"] = data["Date"].dt.month_name()

    if "Season" not in data.columns:
        data["Season"] = pd.cut(
            data["Month"],
            bins=[0, 2, 5, 9, 12],
            labels=["Winter", "Summer", "Monsoon", "Post-Monsoon"],
            include_lowest=True,
        )
        data.loc[data["Month"] == 12, "Season"] = "Winter"

    data["AQI_Above_500"] = data["AQI"] > 500
    return data


def empty_state(message: str) -> None:
    st.info(message)
    st.stop()


def show_table(label: str, data: pd.DataFrame) -> None:
    """Keep supporting tables available without crowding the dashboard."""
    with st.expander(label):
        st.dataframe(data, hide_index=True, use_container_width=True)


st.title("India Air Quality Explorer")
st.caption("Historical AQI patterns across Bengaluru, Chennai, Delhi, Hyderabad, and Lucknow (2015-2020).")

if not DATA_PATH.exists():
    st.error(
        "Processed data was not found. Save the Phase 1 output as "
        "`data/processed/city_day_cleaned.csv` relative to the project root."
    )
    st.stop()

try:
    df = load_data(str(DATA_PATH))
except (OSError, ValueError) as error:
    st.error(f"The dashboard could not load the processed data: {error}")
    st.stop()

available_cities = [city for city in CITY_ORDER if city in set(df["City"].dropna())]
available_cities += sorted(set(df["City"].dropna()) - set(available_cities))
available_years = sorted(df["Year"].dropna().unique().tolist())
min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

st.sidebar.header("Filters")
selected_cities = st.sidebar.multiselect(
    "Cities",
    options=available_cities,
    default=available_cities,
)
selected_years = st.sidebar.multiselect(
    "Years",
    options=available_years,
    default=available_years,
)
selected_dates = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if not selected_cities or not selected_years:
    empty_state("Choose at least one city and one year to see the dashboard.")

if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = end_date = selected_dates

filtered_df = df.loc[
    df["City"].isin(selected_cities)
    & df["Year"].isin(selected_years)
    & df["Date"].between(pd.Timestamp(start_date), pd.Timestamp(end_date))
].copy()
aqi_df = filtered_df.dropna(subset=["AQI"]).copy()

if aqi_df.empty:
    empty_state("No AQI records match the selected filters. Try a wider date range or more cities.")

poor_or_worse = aqi_df["AQI_Bucket"].isin(["Poor", "Very Poor", "Severe"]).mean() * 100
metric_columns = st.columns(4)
metric_columns[0].metric("Available AQI records", f"{len(aqi_df):,}")
metric_columns[1].metric("Typical AQI", f"{aqi_df['AQI'].median():.0f}")
metric_columns[2].metric("Poor or worse", f"{poor_or_worse:.1f}%")
metric_columns[3].metric("AQI values above 500", f"{aqi_df['AQI_Above_500'].sum():,}")

overview_tab, city_tab, seasonal_tab, pollutant_tab, episodes_tab, explorer_tab = st.tabs(
    ["Overview", "City comparison", "Seasonal trends", "Pollutants", "High-AQI periods", "Data explorer"]
)

with overview_tab:
    st.subheader("Overall air-quality picture")
    category_counts = (
        aqi_df["AQI_Bucket"]
        .value_counts()
        .reindex(AQI_BUCKET_ORDER, fill_value=0)
        .rename_axis("AQI_Bucket")
        .reset_index(name="Records")
    )
    category_counts["Percent"] = category_counts["Records"] / len(aqi_df) * 100

    annual_overall = (
        aqi_df.groupby("Year", as_index=False)["AQI"]
        .median()
        .rename(columns={"AQI": "Median AQI"})
    )

    left, right = st.columns(2)
    with left:
        category_chart = px.bar(
            category_counts,
            x="AQI_Bucket",
            y="Percent",
            color="AQI_Bucket",
            category_orders={"AQI_Bucket": AQI_BUCKET_ORDER},
            color_discrete_map=AQI_BUCKET_COLOURS,
            labels={"AQI_Bucket": "AQI category", "Percent": "Percentage of available AQI records"},
            title="AQI categories",
        )
        category_chart.update_layout(showlegend=False)
        st.plotly_chart(category_chart, use_container_width=True)
        most_common_category = category_counts.loc[category_counts["Percent"].idxmax()]
        st.caption(
            f"{most_common_category['AQI_Bucket']} is the most common category in the current selection "
            f"({most_common_category['Percent']:.1f}% of available AQI records)."
        )
        show_table("Show AQI category data", category_counts)
    with right:
        annual_chart = px.line(
            annual_overall,
            x="Year",
            y="Median AQI",
            markers=True,
            title="Typical AQI by year",
        )
        annual_chart.update_xaxes(dtick=1)
        st.plotly_chart(annual_chart, use_container_width=True)
        highest_year = annual_overall.loc[annual_overall["Median AQI"].idxmax()]
        st.caption(
            f"The highest typical AQI in the current selection was {highest_year['Median AQI']:.0f} "
            f"in {int(highest_year['Year'])}."
        )
        show_table("Show yearly AQI data", annual_overall)

    st.info(
        "The dashboard uses the median as the typical AQI because a small number of unusually high values can raise an average. "
        "Year 2020 is partial and should be compared cautiously."
    )

with city_tab:
    st.subheader("How cities compare")
    city_summary = (
        aqi_df.groupby("City", as_index=False)["AQI"]
        .agg(Median="median", Mean="mean", Records="count")
        .sort_values("Median", ascending=False)
    )
    city_chart = px.bar(
        city_summary,
        x="City",
        y="Median",
        color="Median",
        color_continuous_scale="Reds",
        hover_data={"Mean": ":.1f", "Records": ":,"},
        labels={"Median": "Typical AQI"},
        title="Typical AQI by city",
    )
    st.plotly_chart(city_chart, use_container_width=True)
    highest_city = city_summary.iloc[0]
    lowest_city = city_summary.iloc[-1]
    st.caption(
        f"{highest_city['City']} has the highest typical AQI ({highest_city['Median']:.0f}) and "
        f"{lowest_city['City']} has the lowest ({lowest_city['Median']:.0f}) in the current selection."
    )
    show_table("Show city comparison data", city_summary)

    yearly_city = (
        aqi_df.groupby(["Year", "City"], as_index=False)["AQI"]
        .median()
        .rename(columns={"AQI": "Median AQI"})
    )
    yearly_chart = px.line(
        yearly_city,
        x="Year",
        y="Median AQI",
        color="City",
        markers=True,
        category_orders={"City": available_cities},
        title="Yearly typical AQI by city",
    )
    yearly_chart.update_xaxes(dtick=1)
    st.plotly_chart(yearly_chart, use_container_width=True)
    st.caption("Each line shows the typical AQI for one city in each year. The 2020 values cover only part of the year.")
    show_table("Show city-year AQI data", yearly_city)

with seasonal_tab:
    st.subheader("Monthly and seasonal patterns")
    monthly = (
        aqi_df.groupby(["Month", "City"], as_index=False)["AQI"]
        .median()
        .rename(columns={"AQI": "Median AQI"})
    )
    monthly_chart = px.line(
        monthly,
        x="Month",
        y="Median AQI",
        color="City",
        markers=True,
        category_orders={"City": available_cities},
        title="Typical AQI by month and city",
    )
    monthly_chart.update_xaxes(tickmode="array", tickvals=list(range(1, 13)), ticktext=MONTH_TICKS)
    st.plotly_chart(monthly_chart, use_container_width=True)
    highest_month = monthly.loc[monthly["Median AQI"].idxmax()]
    lowest_month = monthly.loc[monthly["Median AQI"].idxmin()]
    st.caption(
        f"The highest month-city combination is {highest_month['City']} in {MONTH_TICKS[int(highest_month['Month']) - 1]} "
        f"({highest_month['Median AQI']:.0f}); the lowest is {lowest_month['City']} in "
        f"{MONTH_TICKS[int(lowest_month['Month']) - 1]} ({lowest_month['Median AQI']:.0f})."
    )
    show_table("Show monthly AQI data", monthly)

    seasonal = (
        aqi_df.groupby(["Season", "City"], as_index=False)["AQI"]
        .median()
        .rename(columns={"AQI": "Median AQI"})
    )
    seasonal_chart = px.bar(
        seasonal,
        x="Season",
        y="Median AQI",
        color="City",
        barmode="group",
        category_orders={"Season": SEASON_ORDER, "City": available_cities},
        title="Typical AQI by season and city",
    )
    st.plotly_chart(seasonal_chart, use_container_width=True)
    highest_season = seasonal.loc[seasonal["Median AQI"].idxmax()]
    lowest_season = seasonal.loc[seasonal["Median AQI"].idxmin()]
    st.caption(
        f"The highest seasonal value is {highest_season['City']} in {highest_season['Season']} "
        f"({highest_season['Median AQI']:.0f}); the lowest is {lowest_season['City']} in "
        f"{lowest_season['Season']} ({lowest_season['Median AQI']:.0f})."
    )
    show_table("Show seasonal AQI data", seasonal)

with pollutant_tab:
    st.subheader("Pollutants and AQI")
    pollutants = [column for column in ["PM2.5", "PM10", "NO2", "SO2"] if column in aqi_df.columns]
    if not pollutants:
        st.warning("No planned pollutant columns are available in the processed dataset.")
    else:
        correlation_data = pd.DataFrame(
            {
                "Correlation with AQI": aqi_df[pollutants].corrwith(aqi_df["AQI"]),
                "Available paired records": aqi_df[pollutants].notna().sum(),
            }
        ).reset_index(names="Pollutant")
        correlation_data = correlation_data.sort_values("Correlation with AQI", ascending=False)

        correlation_chart = px.bar(
            correlation_data,
            x="Pollutant",
            y="Correlation with AQI",
            color="Available paired records",
            color_continuous_scale="Blues",
            range_y=[0, 1],
            title="Linear association with AQI",
        )
        st.plotly_chart(correlation_chart, use_container_width=True)
        strongest_pollutant = correlation_data.iloc[0]
        st.caption(
            f"{strongest_pollutant['Pollutant']} has the strongest linear relationship with AQI in the current selection "
            f"(correlation {strongest_pollutant['Correlation with AQI']:.2f}). Correlation does not prove cause and effect."
        )
        show_table("Show pollutant correlation data", correlation_data)

        selected_pollutant = st.selectbox("Choose a pollutant to explore", pollutants)
        pollutant_data = aqi_df.dropna(subset=[selected_pollutant]).copy()
        selected_correlation = pollutant_data[selected_pollutant].corr(pollutant_data["AQI"])
        selected_coverage = len(pollutant_data) / len(aqi_df) * 100
        left, right = st.columns(2)
        left.metric("Correlation with AQI", f"{selected_correlation:.3f}")
        right.metric("Available paired records", f"{len(pollutant_data):,}", f"{selected_coverage:.1f}% of AQI records")

        pollutant_chart = px.scatter(
            pollutant_data,
            x=selected_pollutant,
            y="AQI",
            color="City",
            hover_data=["Date", "AQI_Bucket"],
            opacity=0.35,
            labels={selected_pollutant: f"{selected_pollutant} concentration"},
            title=f"{selected_pollutant} and AQI",
        )
        st.plotly_chart(pollutant_chart, use_container_width=True)
        st.caption(
            f"Higher {selected_pollutant} values tend to occur with {'higher' if selected_correlation >= 0 else 'lower'} AQI "
            f"in this filtered data. Use the coverage figure when judging how reliable this pattern is."
        )

        pollutant_monthly = (
            pollutant_data.groupby(["Month", "City"], as_index=False)[selected_pollutant]
            .median()
            .rename(columns={selected_pollutant: "Median concentration"})
        )
        pollutant_trend_chart = px.line(
            pollutant_monthly,
            x="Month",
            y="Median concentration",
            color="City",
            markers=True,
            category_orders={"City": available_cities},
            title=f"Typical {selected_pollutant} level by month and city",
        )
        pollutant_trend_chart.update_xaxes(tickmode="array", tickvals=list(range(1, 13)), ticktext=MONTH_TICKS)
        st.plotly_chart(pollutant_trend_chart, use_container_width=True)
        st.caption(f"This chart compares the usual monthly {selected_pollutant} level across the selected cities.")
        show_table("Show selected-pollutant data", pollutant_monthly)

with episodes_tab:
    st.subheader("Repeated unusually high AQI periods")
    high_aqi = aqi_df.loc[aqi_df["AQI_Above_500"]].copy()
    if high_aqi.empty:
        st.info("No AQI values above 500 match the current filters.")
    else:
        high_periods = (
            high_aqi.groupby(["City", "Year", "Month", "Month_Name"], as_index=False)
            .agg(
                Days_above_500=("AQI", "count"),
                Median_AQI=("AQI", "median"),
                Max_AQI=("AQI", "max"),
            )
            .sort_values("Days_above_500", ascending=False)
            .head(10)
        )
        high_periods["Period"] = (
            high_periods["City"]
            + " - "
            + high_periods["Month_Name"]
            + " "
            + high_periods["Year"].astype(str)
        )
        high_periods = high_periods.sort_values("Days_above_500")
        episodes_chart = px.bar(
            high_periods,
            x="Days_above_500",
            y="Period",
            orientation="h",
            color_discrete_sequence=["#C72C48"],
            labels={"Days_above_500": "Number of days with AQI above 500"},
            title="City-months with the most AQI values above 500",
        )
        st.plotly_chart(episodes_chart, use_container_width=True)
        most_frequent_period = high_periods.iloc[-1]
        st.caption(
            f"{most_frequent_period['Period']} has the most recorded AQI values above 500 "
            f"({most_frequent_period['Days_above_500']} days) in the current selection."
        )
        show_table(
            "Show high-AQI period data",
            high_periods[["City", "Year", "Month_Name", "Days_above_500", "Median_AQI", "Max_AQI"]],
        )

with explorer_tab:
    st.subheader("Explore the filtered data")
    st.caption("This table includes every record that matches the sidebar filters, including rows where AQI is missing.")
    display_columns = [
        column
        for column in [
            "City", "Date", "AQI", "AQI_Bucket", "PM2.5", "PM10", "NO2", "SO2",
            "Year", "Month", "Month_Name", "Season", "AQI_Above_500",
        ]
        if column in filtered_df.columns
    ]
    explorer_data = filtered_df[display_columns].sort_values(["City", "Date"])
    st.dataframe(explorer_data, hide_index=True, use_container_width=True, height=500)
    st.download_button(
        "Download filtered data as CSV",
        data=explorer_data.to_csv(index=False).encode("utf-8"),
        file_name="filtered_aqi_data.csv",
        mime="text/csv",
    )

with st.expander("Data notes and limitations"):
    st.markdown(
        """
        - The dashboard covers the five selected cities only; it does not represent every Indian city.
        - 2020 is a partial year, so comparisons involving it should be interpreted cautiously.
        - Rows without AQI are excluded from AQI charts. Pollutant charts use available paired values only.
        - AQI values above 500 are retained and highlighted as unusual observations, not treated as confirmed errors.
        - Correlation shows association, not causation.
        """
    )
