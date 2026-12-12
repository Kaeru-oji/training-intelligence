
import streamlit as st
import pandas as pd

from src.ingestion import load_sheet
from src.transformation import transform_activities
from src.metrics import (
    calculate_kpis,
    format_pace,
    weekly_summary
)
from src.visualisation import (
    weekly_volume_chart,
    activity_breakdown_chart
)


st.set_page_config(
    page_title="Training Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("Training Intelligence")
st.caption("Personal performance analytics")

if st.sidebar.button("Refresh data"):
    load_sheet.clear()
    st.rerun()

# Load data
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

if df.empty:
    st.info("Add activities to your Google Sheet.")
    st.stop()

# Sidebar filters
st.sidebar.header("Filters")

date_range = st.sidebar.date_input(
    "Date range",
    value=(df["Date"].min().date(),
           df["Date"].max().date())
)

sports = sorted(df["Sport"].unique())

selected_sports = st.sidebar.multiselect(
    "Sport",
    options=sports,
    default=sports
)

if len(date_range) != 2:
    st.info("Select a start and end date.")
    st.stop()

start, end = map(pd.Timestamp, date_range)

filtered = df[
    df["Date"].between(start, end)
    & df["Sport"].isin(selected_sports)
]

if filtered.empty:
    st.info("No activities match the selected filters.")
    st.stop()

# KPI calculations
kpis = calculate_kpis(filtered)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Running distance",
    f"{kpis['running_distance']:.1f} km"
)

c2.metric(
    "Training time",
    f"{kpis['training_hours']:.1f} hrs"
)

c3.metric(
    "Running pace",
    format_pace(kpis["average_pace"])
)

c4.metric(
    "Training sessions",
    kpis["sessions"]
)

st.divider()

# Charts
left, right = st.columns([2, 1])

with left:
    st.plotly_chart(
        weekly_volume_chart(weekly_summary(filtered)),
        use_container_width=True
    )

with right:
    st.plotly_chart(
        activity_breakdown_chart(filtered),
        use_container_width=True
    )

# Recent activities
st.subheader("Recent activities")

st.dataframe(
    filtered.sort_values("Date", ascending=False)[[
        "Date", "Sport", "Session_Type",
        "Duration_Min", "Distance_KM", "RPE"
    ]].head(10),
    hide_index=True,
    use_container_width=True
)


st.subheader("Weekly goals")

goals = load_sheet("Goals")

today = pd.Timestamp.today().normalize()

week_start = today - pd.Timedelta(
    days=today.dayofweek
)

current_week = df[
    df["Date"].between(week_start, today)
]

for _, goal in goals.iterrows():

    if goal["Period"] != "Weekly":
        continue

    sport = goal["Sport"]
    metric = goal["Metric"]
    target = float(goal["Target"])

    if target <= 0:
        continue

    subset = (
        current_week
        if sport == "All"
        else current_week[current_week["Sport"] == sport]
    )

    if metric == "Sessions":
        actual = subset["Activity_ID"].nunique()

    elif metric in ["Distance_KM", "Duration_Min"]:
        actual = subset[metric].sum()

    else:
        continue

    progress = actual / target

    st.write(
        f"**{sport} — {metric}**: "
        f"{actual:g} / {target:g}"
    )

    st.progress(min(progress, 1.0))

