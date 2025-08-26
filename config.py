import os
from dotenv import load_dotenv

load_dotenv()

# ---------------- Microsoft Graph ----------------
CLIENT_ID = os.getenv("CLIENT_ID")
TENANT_ID = os.getenv("TENANT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
TARGET_USER = os.getenv("TARGET_USER")

# ---------------- aiXplain ----------------
AIXPLAIN_API_KEY = os.getenv("AIXPLAIN_API_KEY")
AIXPLAIN_MODEL_ID = os.getenv("AIXPLAIN_MODEL_ID", "64788e666eb56313aa7ebac1")

# ---------------- OneDrive ----------------
ONEDRIVE_FOLDER_ID = os.getenv("ONEDRIVE_FOLDER_ID")
