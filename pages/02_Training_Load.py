
import streamlit as st
import pandas as pd
import plotly.express as px

from src.ingestion import load_sheet
from src.transformation import transform_activities
from src.metrics import daily_training_load
from src.visualisation import style_chart

st.set_page_config(layout="wide")
st.title("Training Load")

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
    st.info("No activities recorded.")
    st.stop()

if df["RPE"].isna().any():
    st.warning(
        "Some sessions have no RPE. "
        "Training load may be understated."
    )

daily = daily_training_load(
    df,
    end_date=max(
        pd.Timestamp.today().normalize(),
        df["Date"].max()
    )
)

latest = daily.iloc[-1]

c1, c2, c3 = st.columns(3)

c1.metric(
    "7-day average load",
    f"{latest['Acute_Load']:.0f} AU/day"
    if pd.notna(latest["Acute_Load"]) else "N/A"
)

c2.metric(
    "28-day average load",
    f"{latest['Chronic_Load']:.0f} AU/day"
    if pd.notna(latest["Chronic_Load"]) else "N/A"
)

c3.metric(
    "Last 7 days total",
    f"{daily.tail(7)['Load'].sum(min_count=1):.0f} AU"
)

fig = px.bar(
    daily,
    x="Date",
    y="Load",
    title="Daily training load"
)

st.plotly_chart(
    style_chart(fig),
    use_container_width=True
)

fig = px.line(
    daily,
    x="Date",
    y=["Acute_Load", "Chronic_Load"],
    title="Rolling training load"
)

st.plotly_chart(
    style_chart(fig),
    use_container_width=True
)

st.caption(
    "Training load is a descriptive indicator, "
    "not an injury risk prediction."
)
