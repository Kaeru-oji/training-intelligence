
import plotly.express as px


SPORT_COLOURS = {
    "Running": "#0D9488",
    "Tennis": "#2563EB",
    "Swimming": "#38BDF8",
    "Rowing": "#F59E0B",
    "Strength": "#8B5CF6",
    "Cycling": "#EC4899",
    "Other": "#94A3B8"
}


def style_chart(fig):
    fig.update_layout(
        template="plotly_white",
        font_family="Arial",
        margin=dict(l=10, r=10, t=45, b=10),
        legend_title_text="",
        hovermode="x unified",
        height=340
    )

    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E5E7EB")

    return fig


def weekly_volume_chart(weekly):
    fig = px.bar(
        weekly,
        x="Week_Start",
        y="Duration",
        color="Sport",
        barmode="stack",
        color_discrete_map=SPORT_COLOURS,
        labels={
            "Week_Start": "Week",
            "Duration": "Training minutes"
        },
        title="Weekly training volume"
    )

    return style_chart(fig)


def activity_breakdown_chart(df):
    summary = (
        df.groupby("Sport")["Duration_Min"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        summary,
        names="Sport",
        values="Duration_Min",
        hole=0.65,
        color="Sport",
        color_discrete_map=SPORT_COLOURS,
        title="Training time by sport"
    )

    return style_chart(fig)


def running_distance_chart(weekly):
    fig = px.bar(
        weekly,
        x="Week_Start",
        y="Distance",
        title="Weekly running distance",
        labels={"Distance": "Distance (km)"}
    )

    fig.update_traces(marker_color="#0D9488")

    return style_chart(fig)
