import requests
from azure.identity import ClientSecretCredential
from bs4 import BeautifulSoup
from config import CLIENT_ID, TENANT_ID, CLIENT_SECRET, TARGET_USER


class EmailService:
    def __init__(self):
        self.client_id = CLIENT_ID
        self.tenant_id = TENANT_ID
        self.client_secret = CLIENT_SECRET
        self.target_user = TARGET_USER
        self.token = self._get_access_token()
        self.headers = {"Authorization": f"Bearer {self.token}"}

    def _get_access_token(self) -> str:
        cred = ClientSecretCredential(self.tenant_id, self.client_id, self.client_secret)
        return cred.get_token("https://graph.microsoft.com/.default").token

    # -------------------- EMAIL DETAILS --------------------
    def get_email_details(self, mail_id: str) -> dict:
        """
        Retrieves details of a specific email (metadata + attachments).
        """
        url = f"https://graph.microsoft.com/v1.0/users/{self.target_user}/messages/{mail_id}"
        r = requests.get(url, headers=self.headers)

        if r.status_code != 200:
            return {
                "status": "Failure",
                "error": f"Error retrieving email {mail_id}: {r.status_code} - {r.reason}",
            }

        email_data = r.json()
        attachments = []

        if email_data.get("hasAttachments"):
            attachments_url = f"{url}/attachments"
            r = requests.get(attachments_url, headers=self.headers)
            if r.status_code == 200:
                attachments = [
                    {"name": a["name"], "type": a["contentType"]}
                    for a in r.json().get("value", [])
                ]
            else:
                attachments = [{"error": f"Failed to retrieve attachments: {r.status_code}"}]

        return {
            "receivedDateTime": email_data.get("receivedDateTime"),
            "hasAttachments": email_data.get("hasAttachments"),
            "sender": email_data.get("sender"),
            "toRecipients": email_data.get("toRecipients"),
            "ccRecipients": email_data.get("ccRecipients"),
            "attachments": attachments or "No attachments",
            "body": email_data.get("body"),
        }

    # -------------------- BODY EXTRACTION --------------------
    def extract_plain_text_body(self, email_data: dict) -> str:
        """
        Extracts plain text body from an email data dict.
        """
        if not email_data:
            return "No email data available."

        body = email_data.get("body", {}).get("content")
        if not body:
            return "Email body not found."

        return BeautifulSoup(body, "html.parser").get_text(separator="\n")

    # -------------------- RAW DEBUG --------------------
    def debug_get_email_raw(self, mail_id: str) -> dict:
        """
        Debugging method: raw email JSON.
        """
        url = f"https://graph.microsoft.com/v1.0/users/{self.target_user}/messages/{mail_id}"
        r = requests.get(url, headers=self.headers)
        return r.json()
