
# Training Intelligence

A personal multi-sport training analytics platform.

## Features

- Interactive training overview
- Running performance analytics
- Training load monitoring
- Weekly goal tracking
- Activity history and CSV export

## Technology Stack

- Python
- Pandas
- Google Sheets API
- Streamlit
- Plotly
- Pytest

## Architecture

Google Sheets → Data ingestion → Data transformation
→ Analytics engine → Streamlit dashboard

## Local Setup

1. Clone the repository.
2. Create a Python virtual environment.
3. Install requirements.txt.
4. Configure .streamlit/secrets.toml.
5. Run streamlit run app.py.

## Testing

Run python -m pytest -v.

## Data Privacy

The application uses read-only Google Sheets access.
Credentials and personal training records are not
stored in the Git repository.

## Future Development

- Training calendar heatmap
- Recovery and sleep analytics
- Strava integration
- FastAPI backend
- React frontend
- Automated weekly summaries
