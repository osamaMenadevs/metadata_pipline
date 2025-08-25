from azure.identity import ClientSecretCredential
import requests, os, json
from aixplain.modules.model.utility_model import utility_tool, UtilityModelInput
from aixplain.enums import DataType

@utility_tool(
    name="Get Email Metadata",
    description="Returns the needed metadata for a specific email",
    inputs=[
        UtilityModelInput(name="mailId", type=DataType.TEXT, description="The ID of the email"),
        UtilityModelInput(name="CLIENT_ID", type=DataType.TEXT, description="Microsoft Graph API Client ID"),
        UtilityModelInput(name="TENANT_ID", type=DataType.TEXT, description="Microsoft Graph API Tenant ID"),
        UtilityModelInput(name="CLIENT_SECRET", type=DataType.TEXT, description="Microsoft Graph API Client Secret"),
        UtilityModelInput(name="TARGET_USER", type=DataType.TEXT, description="The target user's email or UPN"),
    ]
)

def get_email_details(mailId: str, CLIENT_ID: str, TENANT_ID: str, CLIENT_SECRET: str, TARGET_USER: str):
    """
    Retrieves specific details for a given email ID using provided credentials.

    Args:
        mailId (str): The ID of the email.
        CLIENT_ID (str): Microsoft Graph API Client ID.
        TENANT_ID (str): Microsoft Graph API Tenant ID.
        CLIENT_SECRET (str): Microsoft Graph API Client Secret.
        TARGET_USER (str): The target user's email or UPN.

    Returns:
        dict: An object containing the requested email metadata, or None if the request fails.
    """
    import os
    os.system("pip install azure-identity")
    from azure.identity import ClientSecretCredential
    import requests
    import json
    try:
        # Acquire token using ClientSecretCredential
        cred = ClientSecretCredential(TENANT_ID, CLIENT_ID, CLIENT_SECRET)
        token = cred.get_token("https://graph.microsoft.com/.default").token
        H = {"Authorization": f"Bearer {token}"}

        # Make the API call
        r = requests.get(f"https://graph.microsoft.com/v1.0/users/{TARGET_USER}/messages/{mailId}", headers=H)

        if r.status_code == 200:
            email_data = r.json()
            attachments = []  # Initialize attachments as empty list

            if email_data.get("hasAttachments"):
                attachments_url = f"https://graph.microsoft.com/v1.0/users/{TARGET_USER}/messages/{mailId}/attachments"
                r = requests.get(attachments_url, headers=H)
                if r.status_code == 200:
                    attachments_data = r.json()
                    # Fixed: access the 'value' key from attachments_data
                    attachments = [{"name": attachment["name"], "type": attachment["contentType"]}
                                 for attachment in attachments_data.get("value", [])]
                else:
                    print(f"Error retrieving attachments: {r.status_code} - {r.reason}")

            return {
                "receivedDateTime": email_data.get("receivedDateTime"),
                "hasAttachments": email_data.get("hasAttachments"),
                "sender": email_data.get("sender"),
                "toRecipients": email_data.get("toRecipients"),
                "ccRecipients": email_data.get("ccRecipients"),
                "attachments": attachments if attachments else "No attachments",
            }
        else:
            print(f"Error retrieving email {mailId}: {r.status_code} - {r.reason}")
            return {"status": "Failure", "data": f"Error retrieving email {mailId}: {r.status_code} - {r.reason}"} # Return a clear failure indicator
    except Exception as e:
        print(f"An error occurred: {e}")
        return {"status": "Error", "data": f"An error occurred: {e}"} # Return a clear error indicator