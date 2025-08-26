import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("CLIENT_ID")
TENANT_ID = os.getenv("TENANT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")

TOKEN_URL = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token"
SCOPE = "https://graph.microsoft.com/.default"

class GraphAuth:
    _token = None
    _expires_at = 0

    @classmethod
    def get_token(cls):
        """Get or refresh the Microsoft Graph access token."""
        if cls._token and time.time() < cls._expires_at - 60:  # قبل ما يخلص بدقيقة
            return cls._token

        payload = {
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "scope": SCOPE,
            "grant_type": "client_credentials"
        }
        response = requests.post(TOKEN_URL, data=payload)
        response.raise_for_status()
        token_data = response.json()

        cls._token = token_data["access_token"]
        cls._expires_at = time.time() + int(token_data["expires_in"])
        return cls._token

    @classmethod
    def get_headers(cls):
        return {"Authorization": f"Bearer {cls.get_token()}"}
