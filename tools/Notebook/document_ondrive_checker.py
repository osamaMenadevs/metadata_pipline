import pandas as pd
import requests
from io import StringIO

def check_document_id_in_csv(csv_file_id: str, target_user: str, headers: dict, search_id: str) -> bool:
    """
    Searches a CSV file on OneDrive for a specific document ID.

    Args:
        csv_file_id (str): The ID of the CSV file on OneDrive.
        target_user (str): The User Principal Name (UPN) or ID of the target user.
        headers (dict): The headers for the Graph API request, including the Authorization token.
        search_id (str): The document ID to search for within the CSV.

    Returns:
        bool: True if the document ID is found in the CSV, False otherwise.
    """
    # 1. Download the CSV file content
    download_info_url = f"https://graph.microsoft.com/v1.0/users/{target_user}/drive/items/{csv_file_id}"
    r_info = requests.get(download_info_url, headers=headers)

    if r_info.status_code == 200:
        file_info = r_info.json()
        download_url = file_info.get("@microsoft.graph.downloadUrl")

        if download_url:
            r_download = requests.get(download_url)
            if r_download.status_code == 200:
                # Read the CSV content into a DataFrame
                csv_content = r_download.content.decode('utf-8')
                if csv_content:
                    try:
                        df = pd.read_csv(StringIO(csv_content))
                        # Check if the 'id' column exists and the search_id is in it
                        if 'id' in df.columns and search_id in df['id'].values:
                            print(f"Document ID '{search_id}' found in the CSV.")
                            return True
                        else:
                            print(f"Document ID '{search_id}' not found in the CSV or 'id' column missing.")
                            return False
                    except pd.errors.EmptyDataError:
                        print("CSV file is empty.")
                        return False
                    except Exception as e:
                        print(f"Error reading CSV file: {e}")
                        return False
                else:
                    print("CSV file is empty.")
                    return False
            else:
                print(f"Error downloading CSV file: {r_download.status_code} - {r_download.reason}")
                return False
        else:
            print("Download URL not found for the CSV file.")
            return False
    else:
        print(f"Error getting CSV file information: {r_info.status_code} - {r_info.reason}")
        return False