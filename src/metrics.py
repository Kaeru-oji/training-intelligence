
import pandas as pd


def format_pace(pace):
    if pd.isna(pace) or pace <= 0:
        return "N/A"

    total_seconds = round(pace * 60)
    minutes, seconds = divmod(total_seconds, 60)

    return f"{minutes}:{seconds:02d}"


def calculate_kpis(df):
    runs = df[
        df["Sport"].eq("Running")
        & df["Distance_KM"].gt(0)
    ]

    distance = runs["Distance_KM"].sum()
    duration = runs["Duration_Min"].sum()

    return {
        "sessions": df["Activity_ID"].nunique(),
        "training_hours": df["Duration_Min"].sum() / 60,
        "running_distance": distance,
        "average_pace": (
            duration / distance if distance > 0 else None
        ),
        "active_days": df["Date"].nunique(),
        "average_rpe": df["RPE"].mean(),
        "training_load": df["Training_Load"].sum(min_count=1)
    }


def weekly_summary(df):
    return (
        df.groupby(["Week_Start", "Sport"])
        .agg(
            Sessions=("Activity_ID", "nunique"),
            Duration=("Duration_Min", "sum"),
            Distance=("Distance_KM", "sum"),
            Load=("Training_Load",
                  lambda x: x.sum(min_count=1))
        )
        .reset_index()
    )


def running_summary(df):
    runs = df[
        df["Sport"].eq("Running")
        & df["Distance_KM"].gt(0)
    ]

    weekly = (
        runs.groupby("Week_Start")
        .agg(
            Distance=("Distance_KM", "sum"),
            Duration=("Duration_Min", "sum"),
            Sessions=("Activity_ID", "nunique")
        )
        .reset_index()
    )

    weekly["Pace"] = (
        weekly["Duration"] / weekly["Distance"]
    )

    return weekly


def daily_training_load(df, end_date=None):
    daily = (
        df.groupby("Date")["Training_Load"]
        .sum(min_count=1)
        .sort_index()
    )

    if daily.empty:
        return pd.DataFrame()

    end = (
        pd.Timestamp(end_date).normalize()
        if end_date is not None
        else daily.index.max()
    )

    calendar = pd.date_range(
        daily.index.min(), end, freq="D"
    )

    # Days without recorded activities are treated as rest days
    daily = daily.reindex(calendar, fill_value=0)

    result = daily.to_frame("Load")
    result.index.name = "Date"

    result["Acute_Load"] = (
        result["Load"].rolling(7, min_periods=7).mean()
    )

    result["Chronic_Load"] = (
        result["Load"].rolling(28, min_periods=28).mean()
    )

    return result.reset_index()