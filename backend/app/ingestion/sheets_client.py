import os

from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

load_dotenv()

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly",
]

GOOGLE_SA_FILE = os.getenv("GOOGLE_SA_FILE")
SHEET_ID = os.getenv("SHEET_ID")


def read_all_rows():
    if not GOOGLE_SA_FILE:
        raise ValueError("GOOGLE_SA_FILE belum diatur di .env")

    if not SHEET_ID:
        raise ValueError("SHEET_ID belum diatur di .env")

    credentials = Credentials.from_service_account_file(
        GOOGLE_SA_FILE,
        scopes=SCOPES,
    )

    service = build(
        "sheets",
        "v4",
        credentials=credentials,
    )

    spreadsheet = service.spreadsheets().get(
        spreadsheetId=SHEET_ID
    ).execute()

    sheet_name = spreadsheet["sheets"][0]["properties"]["title"]

    result = service.spreadsheets().values().get(
        spreadsheetId=SHEET_ID,
        range=sheet_name,
    ).execute()

    return result.get("values", [])