import requests
def download_onedrive_file(file_id: str, target_user: str, headers: dict, local_file_name: str):
    """
    Downloads a file with the given ID from the target user's OneDrive to a local file.

    Args:
        file_id (str): The ID of the file to download.
        target_user (str): The User Principal Name (UPN) or ID of the target user.
        headers (dict): The headers for the Graph API request, including the Authorization token.
        local_file_name (str): The name to save the downloaded file as locally.
    """
    # Get the download URL for the file
    download_info_url = f"https://graph.microsoft.com/v1.0/users/{target_user}/drive/items/{file_id}"

    r_info = requests.get(download_info_url, headers=headers)

    if r_info.status_code == 200:
        file_info = r_info.json()
        download_url = file_info.get("@microsoft.graph.downloadUrl")

        if download_url:
            # Download the file content
            r_download = requests.get(download_url)

            if r_download.status_code == 200:
                # Save the downloaded content to a local file
                with open(local_file_name, 'wb') as f:
                    f.write(r_download.content)
                print(f"File '{local_file_name}' downloaded successfully.")
            else:
                print(f"Error downloading file: {r_download.status_code} - {r_download.reason}")
        else:
            print("Download URL not found for the file.")
    else:
        print(f"Error getting file information: {r_info.status_code} - {r_info.reason}")