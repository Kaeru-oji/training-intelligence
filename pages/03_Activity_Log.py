
import streamlit as st

from src.ingestion import load_sheet
from src.transformation import transform_activities

st.set_page_config(layout="wide")
st.title("Activity Explorer")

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

sports = st.multiselect(
    "Filter by sport",
    options=sorted(df["Sport"].unique()),
    default=sorted(df["Sport"].unique())
)

filtered = df[df["Sport"].isin(sports)]

st.caption(f"{len(filtered)} activities")

st.dataframe(
    filtered.sort_values("Date", ascending=False),
    hide_index=True,
    use_container_width=True,
    column_config={
        "Date": st.column_config.DateColumn(
            "Date", format="DD MMM YYYY"
        ),
        "Distance_KM": st.column_config.NumberColumn(
            "Distance (km)", format="%.2f"
        ),
        "RPE": st.column_config.ProgressColumn(
            "RPE", min_value=0, max_value=10
        )
    }
)

st.download_button(
    "Download activities",
    data=filtered.to_csv(index=False),
    file_name="training_activities.csv",
    mime="text/csv"
)
