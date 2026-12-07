
import pandas as pd
import numpy as np


def transform_activities(df):
    df = df.copy()

    required = [
        "Activity_ID", "Date", "Sport",
        "Duration_Min", "Distance_KM", "RPE"
    ]

    missing = set(required) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df["Date"] = pd.to_datetime(
        df["Date"], errors="coerce"
    ).dt.normalize()

    numeric_columns = [
        "Duration_Min", "Distance_KM",
        "Avg_HR", "RPE"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            )

    df["Sport"] = (
        df["Sport"].astype(str).str.strip().str.title()
    )

    # Validate essential fields
    invalid = (
        df["Date"].isna()
        | df["Duration_Min"].isna()
        | (df["Duration_Min"] <= 0)
        | df["Activity_ID"].astype(str).str.strip().eq("")
        | df["Sport"].isin(["", "Nan", "None"])
    )

    if invalid.any():
        raise ValueError("Invalid activity records detected")

    if df["Activity_ID"].duplicated().any():
        raise ValueError("Duplicate activity IDs detected")

    if (df["Distance_KM"] < 0).any():
        raise ValueError("Negative distance detected")

    invalid_rpe = (
        df["RPE"].notna()
        & ~df["RPE"].between(1, 10)
    )

    if invalid_rpe.any():
        raise ValueError("RPE must be between 1 and 10")

    # Calendar attributes
    df["Week_Start"] = (
        df["Date"]
        - pd.to_timedelta(
            df["Date"].dt.dayofweek, unit="D"
        )
    )

    df["Month"] = df["Date"].dt.to_period("M").astype(str)

    # Running pace in decimal minutes per km
    df["Pace"] = (
        df["Duration_Min"]
        / df["Distance_KM"].where(df["Distance_KM"] > 0)
    ).where(df["Sport"].eq("Running"))

    # Training load: session RPE method
    df["Training_Load"] = (
        df["Duration_Min"] * df["RPE"]
    )

    # Speed in km/h
    df["Speed_KMH"] = (
        df["Distance_KM"] / df["Duration_Min"] * 60
    )

    return df.sort_values("Date").reset_index(drop=True)
