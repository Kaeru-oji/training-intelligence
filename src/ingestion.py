import gspread
import pandas as pd
import streamlit as st

from google.oauth2.service_account import Credentials


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly"
]


@st.cache_data(ttl=300)
def load_sheet(sheet_name="Activities"):
    credentials = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]),
        scopes=SCOPES
    )

    client = gspread.authorize(credentials)

    spreadsheet = client.open_by_key(
        st.secrets["google_sheets"]["spreadsheet_id"]
    )

    worksheet = spreadsheet.worksheet(sheet_name)

    records = worksheet.get_all_records()

    return pd.DataFrame(records)
