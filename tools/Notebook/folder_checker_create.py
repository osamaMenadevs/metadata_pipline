import requests
def get_or_create_metadata_file(folder_id: str, target_user: str, headers: dict, file_name: str):
    """
    Checks if a metadata CSV file exists in the specified OneDrive folder.
    If it exists, returns its ID. If not, creates the file and returns its ID.

    Args:
        folder_id (str): The ID of the OneDrive folder where the file should be.
        target_user (str): The User Principal Name (UPN) or ID of the target user.
        headers (dict): The headers for the Graph API request, including the Authorization token.
        file_name (str): The name of the metadata file.

    Returns:
        str: The ID of the metadata file, or None if an error occurred.
    """
    # 1. Check if the file exists
    check_file_url = f"https://graph.microsoft.com/v1.0/users/{target_user}/drive/items/{folder_id}/children/{file_name}"
    r_check = requests.get(check_file_url, headers=headers)

    if r_check.status_code == 200:
        # File exists, get its ID
        file_data = r_check.json()
        docs_file_id = file_data.get("id")
        print(f"'{file_name}' already exists. File ID: {docs_file_id}")
        return docs_file_id
    elif r_check.status_code == 404:
        # File does not exist, create it
        print(f"'{file_name}' not found. Creating the file...")
        create_file_url = f"https://graph.microsoft.com/v1.0/users/{target_user}/drive/items/{folder_id}:/{file_name}:/content"
        # You can provide initial content for the file here if needed
        initial_content = "" # Empty content for now
        r_create = requests.put(create_file_url, headers=headers, data=initial_content)

        if r_create.status_code in [200, 201]:
            created_file_data = r_create.json()
            docs_file_id = created_file_data.get("id")
            print(f"'{file_name}' created successfully. File ID: {docs_file_id}")
            return docs_file_id
        else:
            print(f"Error creating file '{file_name}': {r_create.status_code} - {r_create.reason}")
            return None
    else:
        # Handle other potential errors during the check
        print(f"Error checking for file '{file_name}': {r_check.status_code} - {r_check.reason}")
        return None