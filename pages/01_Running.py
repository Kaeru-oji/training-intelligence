
import streamlit as st
import plotly.express as px

from src.ingestion import load_sheet
from src.transformation import transform_activities
from src.metrics import (
    calculate_kpis,
    running_summary,
    format_pace
)
from src.visualisation import (
    running_distance_chart,
    style_chart
)

st.set_page_config(layout="wide")
st.title("Running Performance")

try:
    df = transform_activities(
        load_sheet("Activities")
    )

except Exception:
    st.error(
        "Unable to load activity data. "
        "Please check the data source and configuration."
    )
    st.stop()

runs = df[
    df["Sport"].eq("Running")
    & df["Distance_KM"].gt(0)
]

if runs.empty:
    st.info("No running activities recorded.")
    st.stop()

weekly = running_summary(runs)
kpis = calculate_kpis(runs)

c1, c2, c3 = st.columns(3)

c1.metric(
    "Total distance",
    f"{kpis['running_distance']:.1f} km"
)

c2.metric(
    "Average pace",
    format_pace(kpis["average_pace"])
)

c3.metric(
    "Longest run",
    f"{runs['Distance_KM'].max():.1f} km"
)

st.plotly_chart(
    running_distance_chart(weekly),
    use_container_width=True
)

fig = px.line(
    weekly,
    x="Week_Start",
    y="Pace",
    markers=True,
    title="Weekly average running pace"
)

# Lower pace means faster running
fig.update_yaxes(autorange="reversed")

st.plotly_chart(
    style_chart(fig),
    use_container_width=True
)

if "Avg_HR" in runs.columns:
    hr_runs = runs.dropna(subset=["Avg_HR"])

    if not hr_runs.empty:
        fig = px.scatter(
            hr_runs,
            x="Avg_HR",
            y="Speed_KMH",
            color="Session_Type",
            hover_data=["Date", "Distance_KM"],
            title="Running speed vs heart rate"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )
