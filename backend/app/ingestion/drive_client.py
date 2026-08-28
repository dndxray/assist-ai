import io
import os
import re
import tempfile
from contextlib import contextmanager
from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
GOOGLE_SA_FILE = os.getenv("GOOGLE_SA_FILE")


def validate_filename(actual_name: str, nim: str, meeting_number: int) -> bool:
    pattern = rf"^{nim}_{meeting_number}_E2"
    return re.match(pattern, actual_name) is not None


def get_drive_service():
    if not GOOGLE_SA_FILE:
        raise ValueError("GOOGLE_SA_FILE belum diatur di .env")
    creds = service_account.Credentials.from_service_account_file(GOOGLE_SA_FILE, scopes=SCOPES)
    return build("drive", "v3", credentials=creds)


def get_file_metadata(file_id: str) -> dict:
    service = get_drive_service()
    return service.files().get(fileId=file_id, fields="id, name, mimeType, size").execute()


def download_file(file_id: str, dest_path: str) -> str:
    service = get_drive_service()
    request = service.files().get_media(fileId=file_id)
    with io.FileIO(dest_path, "wb") as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    return dest_path

@contextmanager
def temp_download(file_id: str):
    fd, path = tempfile.mkstemp()
    os.close(fd)
    try:
        download_file(file_id, path)
        yield path
    finally:
        if os.path.exists(path):
            os.remove(path)