import requests
from azure.identity import ClientSecretCredential
from config import CLIENT_ID, TENANT_ID, CLIENT_SECRET, TARGET_USER


class MeetingService:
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

    def get_meeting_details(self, meeting_id: str) -> dict:
        
        """
        Retrieves details of a specific meeting by ID.
        """
        url = f"https://graph.microsoft.com/v1.0/users/{self.target_user}/events/{meeting_id}"
        r = requests.get(url, headers=self.headers)

        if r.status_code != 200:
            return {
                "status": "Failure",
                "error": f"Error retrieving meeting {meeting_id}: {r.status_code} - {r.reason}",
            }

        meeting_data = r.json()
        return {
            "Subject": meeting_data.get("subject"),
            "Starts": (meeting_data.get("start") or {}).get("dateTime"),
            "Ends": (meeting_data.get("end") or {}).get("dateTime"),
            "Location": (meeting_data.get("location") or {}).get("displayName"),
            "Organizer": (meeting_data.get("organizer") or {}).get("emailAddress", {}).get("address"),
            "Attendees": ", ".join(
                [(a.get("emailAddress") or {}).get("address", "") for a in (meeting_data.get("attendees") or [])]
            ),
            "Online?": meeting_data.get("isOnlineMeeting"),
            "Join URL": (meeting_data.get("onlineMeeting") or {}).get("joinUrl"),
            "Provider": meeting_data.get("onlineMeetingProvider"),
            "Open in Outlook": meeting_data.get("webLink"),
            "Preview": meeting_data.get("bodyPreview"),
            "Meeting ID": meeting_data.get("id"),
            "Summarized Text": meeting_data.get("summarizedText", None),  # default None if not found
        }

    # -------------------- RAW DEBUG --------------------
    def debug_get_meeting_raw(self, meeting_id: str) -> dict:
        """
        Debugging method: raw meeting JSON.
        """
        url = f"https://graph.microsoft.com/v1.0/users/{self.target_user}/events/{meeting_id}"
        r = requests.get(url, headers=self.headers)
        return r.json()
