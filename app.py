import streamlit as st

from src.ingestion import load_sheet
from src.transformation import transform_activities

st.title("Training Intelligence — Data Test")

raw = load_sheet("Activities")
df = transform_activities(raw)

st.success(f"Successfully loaded {len(df)} activities")

st.dataframe(df, use_container_width=True)