import os
import time
from dotenv import load_dotenv
from google import genai
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MIN_INTERVAL = 12 #5 req/menit
_last_call_time = 0

def get_client():
    return genai.Client(api_key=GEMINI_API_KEY)

def _wait_for_rate_limit():
    global _last_call_time
    elapsed = time.time() - _last_call_time
    if elapsed < MIN_INTERVAL:
        time.sleep(MIN_INTERVAL - elapsed)
    _last_call_time = time.time()

def ask_about_pdf(pdf_path: str, prompt: str) -> str:
    _wait_for_rate_limit()
    client = get_client()
    uploaded = client.files.upload(file=pdf_path, config={"mime_type": "application/pdf"})
    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=[uploaded, prompt],
    )
    return response.text