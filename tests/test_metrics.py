
import pandas as pd
import pytest

from src.metrics import calculate_kpis, format_pace
from src.transformation import transform_activities


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "Activity_ID": ["A1", "A2", "A3"],
        "Date": [
            "2026-12-01",
            "2026-12-02",
            "2026-12-02"
        ],
        "Sport": ["Running", "Running", "Tennis"],
        "Duration_Min": [60, 10, 60],
        "Distance_KM": [10, 2, None],
        "RPE": [5, 8, 6]
    })


def test_running_distance(sample_data):
    df = transform_activities(sample_data)

    assert calculate_kpis(df)["running_distance"] == 12


def test_weighted_pace(sample_data):
    df = transform_activities(sample_data)

    assert calculate_kpis(df)["average_pace"] == pytest.approx(
        70 / 12
    )


def test_training_load(sample_data):
    df = transform_activities(sample_data)

    assert calculate_kpis(df)["training_load"] == 740


def test_active_days(sample_data):
    df = transform_activities(sample_data)

    assert calculate_kpis(df)["active_days"] == 2


def test_format_pace():
    assert format_pace(5.5) == "5:30"


def test_duplicate_ids(sample_data):
    sample_data.loc[1, "Activity_ID"] = "A1"

    with pytest.raises(ValueError):
        transform_activities(sample_data)


def test_invalid_duration(sample_data):
    sample_data.loc[0, "Duration_Min"] = -10

    with pytest.raises(ValueError):
        transform_activities(sample_data)
