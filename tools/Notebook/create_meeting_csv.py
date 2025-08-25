import requests
import json

# Assuming token, TARGET_USER, and folder_id are already defined
# Replace 'YOUR_FOLDER_ID' with the actual ID of the folder you want to explore
# folder_id = '01NSBO7Z5REHZTV4C7QZAKFBMV3TRDMWMN' # Assuming this is the correct folder ID from previous output
meeting_file_name = "meeting_metadata.csv"

# 1. Check if the file exists
check_meeting_file_url = f"https://graph.microsoft.com/v1.0/users/{TARGET_USER}/drive/items/{folder_id}/children/{meeting_file_name}"
r_check_meeting = requests.get(check_meeting_file_url, headers=H)

if r_check_meeting.status_code == 200:
    # File exists, get its ID
    meeting_file_data = r_check_meeting.json()
    meeting_file_id = meeting_file_data.get("id")
    print(f"'{meeting_file_name}' already exists. File ID: {meeting_file_id}")
elif r_check_meeting.status_code == 404:
    # File does not exist, create it
    print(f"'{meeting_file_name}' not found. Creating the file...")
    create_meeting_file_url = f"https://graph.microsoft.com/v1.0/users/{TARGET_USER}/drive/items/{folder_id}:/{meeting_file_name}:/content"
    # You can provide initial content for the file here if needed
    initial_content = "" # Empty content for now
    r_create_meeting = requests.put(create_meeting_file_url, headers=H, data=initial_content)

    if r_create_meeting.status_code in [200, 201]:
        created_meeting_file_data = r_create_meeting.json()
        meeting_file_id = created_meeting_file_data.get("id")
        print(f"'{meeting_file_name}' created successfully. File ID: {meeting_file_id}")
    else:
        print(f"Error creating file '{meeting_file_name}': {r_create_meeting.status_code} - {r_create_meeting.reason}")
        meeting_file_id = None
else:
    # Handle other potential errors during the check
    print(f"Error checking for file '{meeting_file_name}': {r_check_meeting.status_code} - {r_check_meeting.reason}")
    meeting_file_id = None

# Return the file ID
print("Meeting File ID:", meeting_file_id)