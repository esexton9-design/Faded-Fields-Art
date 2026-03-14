import gspread
import pandas as pd
from supabase import create_client
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv
import os

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
GOOGLE_CREDS = os.getenv("GOOGLE_CREDS_PATH")

SHEET_ID = "1425e-ABgIF2GMxnOoIQFvu7O8lb9FsXN4PVh709GzHI"

STAGING_TABLE = "events"

# Connect Google Sheets
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]
creds = Credentials.from_service_account_file(GOOGLE_CREDS, scopes=scope)
client = gspread.authorize(creds)

sheet = client.open_by_key(SHEET_ID).sheet1
data = sheet.get_all_records()
df = pd.DataFrame(data)
print(df)

# Convert blank strings to NULL
df = df.replace("", None)

# Connect Supabase
supabase = create_client(SUPABASE_URL, SUPABASE_KEY,)

# Insert into staging
records = df.to_dict(orient="records")

if records:
    response = supabase.schema("staging").from_("events").insert(records).execute()

    if response.data:
        print(f"Inserted {len(response.data)} rows into {STAGING_TABLE}.")
    else:
        print("Insert failed:", response)
else:
    print("No records to insert.")