import pandas as pd
import json
import requests
from io import StringIO

def append_data_to_documents_csv(metadata: dict, file_id: str, target_user: str, headers: dict):
    """
    Appends new data to a CSV file on OneDrive, only if the document ID does not already exist.

    Args:
        metadata (dict): The dictionary containing the data to append.
        file_id (str): The ID of the CSV file on OneDrive.
        target_user (str): The User Principal Name (UPN) or ID of the target user.
        headers (dict): The headers for the Graph API request, including the Authorization token.

    Returns:
        bool: True if data was successfully appended and uploaded, False otherwise.
    """

    metadata['is_indexed'] = False
    metadata['indexed_at'] = "N/A"

    # Convert the new data dictionary to a pandas DataFrame
    new_df = pd.json_normalize(metadata)

    # 1. Download the existing file content
    download_info_url = f"https://graph.microsoft.com/v1.0/users/{target_user}/drive/items/{file_id}"
    r_info = requests.get(download_info_url, headers=headers)

    existing_df = pd.DataFrame() # Initialize an empty DataFrame

    if r_info.status_code == 200:
        file_info = r_info.json()
        download_url = file_info.get("@microsoft.graph.downloadUrl")

        if download_url:
            r_download = requests.get(download_url)
            if r_download.status_code == 200:
                # Read the existing CSV content into a DataFrame
                existing_csv_content = r_download.content.decode('utf-8')
                if existing_csv_content: # Check if the file is not empty
                    try:
                        existing_df = pd.read_csv(StringIO(existing_csv_content))
                    except pd.errors.EmptyDataError:
                        print("Existing CSV file is empty.")
                        existing_df = pd.DataFrame() # Ensure existing_df is empty DataFrame if file is empty
                else:
                    print("Existing CSV file is empty.")
            else:
                print(f"Error downloading existing file: {r_download.status_code} - {r_download.reason}")
                return False # Return False on download error
        else:
            print("Download URL not found for the file.")
            return False # Return False if download URL not found
    else:
        print(f"Error getting existing file information: {r_info.status_code} - {r_info.reason}")
        return False # Return False on error getting file info

    # Check if the document ID already exists in the existing DataFrame
    if 'id' in new_df.columns and not existing_df.empty and new_df['id'].iloc[0] in existing_df['id'].values:
        print(f"Document with ID {new_df['id'].iloc[0]} already exists. Skipping append.")
        return False # Return False if document already exists

    # 2. Append the new data to the existing DataFrame
    # Make sure the columns match or handle discrepancies
    if not existing_df.empty:
        # Align columns before appending
        new_df = new_df.reindex(columns=existing_df.columns, fill_value=None)
        combined_df = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        combined_df = new_df # If existing file was empty or not found, the new data is the combined data


    # 3. Convert the combined DataFrame back to CSV string
    combined_csv_data = combined_df.to_csv(index=False)

    # 4. Upload the combined CSV data back to OneDrive (overwriting the old content)
    upload_url = f"https://graph.microsoft.com/v1.0/users/{target_user}/drive/items/{file_id}/content"

    # Use PUT for updating the entire file content
    r_upload = requests.put(upload_url, headers=headers, data=combined_csv_data)

    if r_upload.status_code == 200:
        print("Data successfully appended and uploaded to documents_metadata.csv on OneDrive")
        return True # Return True on successful upload
    else:
        print(f"Error uploading appended data to OneDrive: {r_upload.status_code} - {r_upload.reason}")
        return False # Return False on upload error