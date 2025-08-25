from azure.identity import ClientSecretCredential
import requests
import json
import os

# Assuming CLIENT_ID, TENANT_ID, CLIENT_SECRET, and TARGET_USER are already defined globally

def get_meeting_details(meetingId: str):
    """
    Retrieves specific details for a given meeting ID.

    Args:
        meetingId (str): The ID of the meeting.

    Returns:
        dict: An object containing the requested meeting details, or None if the request fails.
    """
    import os
    os.system("pip install azure-identity")
    from azure.identity import ClientSecretCredential
    import requests
    import json

    # Define credentials and target user within the function
    CLIENT_ID='1016e5ff-a0a8-46ef-bf04-1b615192f9f7' # client ID
    TENANT_ID="577004e9-01ac-4b21-88a3-10d7c7a39493" # tenant ID
    CLIENT_SECRET="mTr8Q~VZpiXxMkm8BtV38gyUmpw0Y7iY4oWk3c_8" # client secret
    TARGET_USER="executive.assistant@menadevs.io" # the target user's email

    try:


        # Acquire token using ClientSecretCredential (reusing global variables)
        cred = ClientSecretCredential(TENANT_ID, CLIENT_ID, CLIENT_SECRET)
        token = cred.get_token("https://graph.microsoft.com/.default").token
        H = {"Authorization": f"Bearer {token}"}

        # Make the API call to get meeting details
        r = requests.get(f"https://graph.microsoft.com/v1.0/users/{TARGET_USER}/events/{meetingId}", headers=H)

        if r.status_code == 200:
            meeting_data = r.json()
            # You can extract specific fields here if needed, similar to fmt_event
            return {
                "Subject": meeting_data.get("subject"),
                "Starts":  (meeting_data.get("start") or {}).get("dateTime"),
                "Ends":    (meeting_data.get("end") or {}).get("dateTime"),
                "Location": (meeting_data.get("location") or {}).get("displayName"),
                "Organizer": (meeting_data.get("organizer") or {}).get("emailAddress", {}).get("address"),
                "Attendees": ", ".join([(a.get("emailAddress") or {}).get("address", "") for a in (meeting_data.get("attendees") or [])]),
                "Online?": meeting_data.get("isOnlineMeeting"),
                "Join URL": (meeting_data.get("onlineMeeting") or {}).get("joinUrl"),
                "Provider": meeting_data.get("onlineMeetingProvider"),
                "Open in Outlook": meeting_data.get("webLink"),
                "Preview": meeting_data.get("bodyPreview"),
                "Meeting ID": meeting_data.get("id"),
                "Summarized Text": meeting_data.get("summarizedText", None) # Set to None if not found
            }
        else:
            print(f"Error retrieving meeting {meetingId}: {r.status_code} - {r.reason}")
            return {"status": "Failure", "data": f"Error retrieving meeting {meetingId}: {r.status_code} - {r.reason}"} # Return a clear failure indicator
    except Exception as e:
        print(f"An error occurred: {e}")
        return {"status": "Error", "data": f"An error occurred: {e}"} # Return a clear error indicator

# Example usage (Optional - can be in a separate cell)
# meeting_id_example = "YOUR_MEETING_ID" # Replace with an actual meeting ID
# meeting_details = get_meeting_details(meeting_id_example)
# print(json.dumps(meeting_details, indent=4))