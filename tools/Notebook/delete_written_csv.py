import requests
def delete_onedrive_file(file_id: str, target_user: str, headers: dict):
    """
    Deletes a file with the given ID from the target user's OneDrive.

    Args:
        file_id (str): The ID of the file to delete.
        target_user (str): The User Principal Name (UPN) or ID of the target user.
        headers (dict): The headers for the Graph API request, including the Authorization token.
    """
    if file_id:
        delete_url = f"https://graph.microsoft.com/v1.0/users/{target_user}/drive/items/{file_id}"

        r_delete = requests.delete(delete_url, headers=headers)

        if r_delete.status_code == 204:
            print(f"File with ID '{file_id}' deleted successfully from OneDrive.")
        else:
            print(f"Error deleting file with ID '{file_id}': {r_delete.status_code} - {r_delete.reason}")
    else:
        print("File ID is not available. Cannot delete the file.")