import requests
import pandas as pd
from io import StringIO
from pathlib import Path
from typing import Optional, Dict, Any
from config import TARGET_USER


class FileManager:
    """
    Comprehensive OneDrive file manager for handling files, CSV operations, and data management.
    """

    def __init__(self, folder_id: str, headers: dict):
        """
        Args:
            folder_id (str): The ID of the OneDrive folder where operations will happen.
            target_user (str): The User Principal Name (UPN) or ID of the target user.
            headers (dict): The headers for the Graph API request (Authorization, Content-Type, etc.).
        """
        self.folder_id = folder_id
        self.target_user = TARGET_USER
        self.headers = headers

    def get_or_create_file(self, file_name: str, initial_content: str = "") -> Optional[str]:
        """
        Checks if a file exists in OneDrive, if not, creates it.

        Args:
            file_name (str): The name of the file to check or create.
            initial_content (str): Optional content to initialize the file with.

        Returns:
            str | None: The ID of the file if found/created, otherwise None.
        """
        check_file_url = (
            f"https://graph.microsoft.com/v1.0/users/{self.target_user}/drive/items/{self.folder_id}/children/{file_name}"
        )
        r_check = requests.get(check_file_url, headers=self.headers)

        if r_check.status_code == 200:
            file_data = r_check.json()
            file_id = file_data.get("id")
            print(f"✅ '{file_name}' already exists. File ID: {file_id}")
            return file_id

        elif r_check.status_code == 404:
            print(f"⚠️ '{file_name}' not found. Creating the file...")
            create_file_url = (
                f"https://graph.microsoft.com/v1.0/users/{self.target_user}/drive/items/{self.folder_id}:/{file_name}:/content"
            )
            r_create = requests.put(create_file_url, headers=self.headers, data=initial_content)

            if r_create.status_code in [200, 201]:
                created_file_data = r_create.json()
                file_id = created_file_data.get("id")
                print(f"✅ '{file_name}' created successfully. File ID: {file_id}")
                return file_id
            else:
                print(f"❌ Error creating file '{file_name}': {r_create.status_code} - {r_create.reason}")
                return None

        else:
            print(f"❌ Error checking file '{file_name}': {r_check.status_code} - {r_check.reason}")
            return None

    def delete_file(self, file_id: str) -> bool:
        """
        Deletes a file with the given ID from the folder.

        Args:
            file_id (str): The ID of the file to delete.

        Returns:
            bool: True if deleted successfully, False otherwise.
        """
        if not file_id:
            print("⚠️ File ID is not available. Cannot delete the file.")
            return False

        delete_url = f"https://graph.microsoft.com/v1.0/users/{self.target_user}/drive/items/{file_id}"
        r_delete = requests.delete(delete_url, headers=self.headers)

        if r_delete.status_code == 204:
            print(f"🗑️ File with ID '{file_id}' deleted successfully from OneDrive.")
            return True
        else:
            print(f"❌ Error deleting file '{file_id}': {r_delete.status_code} - {r_delete.reason}")
            return False

    def download_file_to_local(self, file_id: str, local_file_name: str) -> bool:
        """
        Downloads a file with the given ID from OneDrive to a local file.

        Args:
            file_id (str): The ID of the file to download.
            local_file_name (str): The name to save the downloaded file as locally.

        Returns:
            bool: True if downloaded successfully, False otherwise.
        """
        download_info_url = f"https://graph.microsoft.com/v1.0/users/{self.target_user}/drive/items/{file_id}"
        r_info = requests.get(download_info_url, headers=self.headers)

        if r_info.status_code == 200:
            file_info = r_info.json()
            download_url = file_info.get("@microsoft.graph.downloadUrl")

            if download_url:
                r_download = requests.get(download_url)

                if r_download.status_code == 200:
                    # Create directory if it doesn't exist
                    Path(local_file_name).parent.mkdir(parents=True, exist_ok=True)
                    
                    with open(local_file_name, 'wb') as f:
                        f.write(r_download.content)
                    print(f"📁 File '{local_file_name}' downloaded successfully.")
                    return True
                else:
                    print(f"❌ Error downloading file: {r_download.status_code} - {r_download.reason}")
                    return False
            else:
                print("❌ Download URL not found for the file.")
                return False
        else:
            print(f"❌ Error getting file information: {r_info.status_code} - {r_info.reason}")
            return False

    def _download_file_content(self, file_id: str) -> Optional[str]:
        """
        Helper method to download file content from OneDrive.

        Args:
            file_id (str): The ID of the file to download.

        Returns:
            str | None: The content of the file if successful, None otherwise.
        """
        download_info_url = f"https://graph.microsoft.com/v1.0/users/{self.target_user}/drive/items/{file_id}"
        r_info = requests.get(download_info_url, headers=self.headers)

        if r_info.status_code == 200:
            file_info = r_info.json()
            download_url = file_info.get("@microsoft.graph.downloadUrl")

            if download_url:
                r_download = requests.get(download_url)
                if r_download.status_code == 200:
                    return r_download.content.decode('utf-8')
                else:
                    print(f"❌ Error downloading file: {r_download.status_code} - {r_download.reason}")
                    return None
            else:
                print("❌ Download URL not found for the file.")
                return None
        else:
            print(f"❌ Error getting file information: {r_info.status_code} - {r_info.reason}")
            return None

    def _upload_file_content(self, file_id: str, content: str) -> bool:
        """
        Helper method to upload content to a file on OneDrive.

        Args:
            file_id (str): The ID of the file to upload to.
            content (str): The content to upload.

        Returns:
            bool: True if upload successful, False otherwise.
        """
        upload_url = f"https://graph.microsoft.com/v1.0/users/{self.target_user}/drive/items/{file_id}/content"
        r_upload = requests.put(upload_url, headers=self.headers, data=content)

        if r_upload.status_code == 200:
            print("✅ Content successfully uploaded to OneDrive")
            return True
        else:
            print(f"❌ Error uploading content to OneDrive: {r_upload.status_code} - {r_upload.reason}")
            return False

    def check_document_id_in_csv(self, csv_file_id: str, search_id: str) -> bool:
        """
        Searches a CSV file on OneDrive for a specific document ID.

        Args:
            csv_file_id (str): The ID of the CSV file on OneDrive.
            search_id (str): The document ID to search for within the CSV.

        Returns:
            bool: True if the document ID is found in the CSV, False otherwise.
        """
        csv_content = self._download_file_content(csv_file_id)
        
        if csv_content is None:
            return False

        if not csv_content.strip():
            print("📄 CSV file is empty.")
            return False

        try:
            df = pd.read_csv(StringIO(csv_content))
            # Check if the 'id' column exists and the search_id is in it
            if 'id' in df.columns and search_id in df['id'].values:
                print(f"✅ Document ID '{search_id}' found in the CSV.")
                return True
            else:
                print(f"⚠️ Document ID '{search_id}' not found in the CSV or 'id' column missing.")
                return False
        except pd.errors.EmptyDataError:
            print("📄 CSV file is empty.")
            return False
        except Exception as e:
            print(f"❌ Error reading CSV file: {e}")
            return False

    def append_data_to_csv(self, csv_file_id: str, metadata: Dict[str, Any], 
                          data_type: str = "document", extra_fields: Optional[Dict[str, Any]] = None) -> bool:
        """
        Universal method to append data to CSV files (documents, emails, meetings).

        Args:
            csv_file_id (str): The ID of the CSV file on OneDrive.
            metadata (dict): The dictionary containing the data to append.
            data_type (str): Type of data ("document", "email", "meeting").
            extra_fields (dict, optional): Additional fields to add to metadata.

        Returns:
            bool: True if data was successfully appended and uploaded, False otherwise.
        """
        # Add type-specific fields
        if data_type == "document":
            metadata['is_indexed'] = False
            metadata['indexed_at'] = "N/A"
        
        # Add extra fields if provided
        if extra_fields:
            metadata.update(extra_fields)

        # Convert the new data dictionary to a pandas DataFrame
        new_df = pd.json_normalize(metadata)

        # Download existing file content
        existing_csv_content = self._download_file_content(csv_file_id)
        
        if existing_csv_content is None:
            return False

        existing_df = pd.DataFrame()  # Initialize an empty DataFrame

        if existing_csv_content.strip():  # Check if the file is not empty
            try:
                existing_df = pd.read_csv(StringIO(existing_csv_content))
            except pd.errors.EmptyDataError:
                print("📄 Existing CSV file is empty.")
                existing_df = pd.DataFrame()

        # Check for duplicate IDs if applicable
        if 'id' in new_df.columns and not existing_df.empty and 'id' in existing_df.columns:
            if new_df['id'].iloc[0] in existing_df['id'].values:
                print(f"⚠️ {data_type.capitalize()} with ID {new_df['id'].iloc[0]} already exists. Skipping append.")
                return False

        # Append the new data to the existing DataFrame
        if not existing_df.empty:
            # Align columns before appending
            new_df = new_df.reindex(columns=existing_df.columns, fill_value=None)
            combined_df = pd.concat([existing_df, new_df], ignore_index=True)
        else:
            combined_df = new_df

        # Convert the combined DataFrame back to CSV string
        combined_csv_data = combined_df.to_csv(index=False)

        # Upload the combined CSV data back to OneDrive
        success = self._upload_file_content(csv_file_id, combined_csv_data)
        
        if success:
            print(f"✅ {data_type.capitalize()} data successfully appended to CSV on OneDrive")
        
        return success

    def append_document_data(self, csv_file_id: str, metadata: Dict[str, Any]) -> bool:
        """
        Specialized method for appending document metadata.

        Args:
            csv_file_id (str): The ID of the CSV file on OneDrive.
            metadata (dict): The dictionary containing the document data to append.

        Returns:
            bool: True if data was successfully appended and uploaded, False otherwise.
        """
        return self.append_data_to_csv(csv_file_id, metadata, "document")

    def append_email_data(self, csv_file_id: str, metadata: Dict[str, Any], summarized: str) -> bool:
        """
        Specialized method for appending email metadata with summary.

        Args:
            csv_file_id (str): The ID of the CSV file on OneDrive.
            metadata (dict): The dictionary containing the email data to append.
            summarized (str): The summarized text from the email.

        Returns:
            bool: True if data was successfully appended and uploaded, False otherwise.
        """
        extra_fields = {'summarized_text': summarized}
        return self.append_data_to_csv(csv_file_id, metadata, "email", extra_fields)

    def append_meeting_data(self, csv_file_id: str, meeting_metadata: Dict[str, Any]) -> bool:
        """
        Specialized method for appending meeting metadata.

        Args:
            csv_file_id (str): The ID of the CSV file on OneDrive.
            meeting_metadata (dict): The dictionary containing the meeting data to append.

        Returns:
            bool: True if data was successfully appended and uploaded, False otherwise.
        """
        return self.append_data_to_csv(csv_file_id, meeting_metadata, "meeting")

    def read_csv_as_dataframe(self, csv_file_id: str) -> Optional[pd.DataFrame]:
        """
        Reads a CSV file from OneDrive and returns it as a pandas DataFrame.

        Args:
            csv_file_id (str): The ID of the CSV file on OneDrive.

        Returns:
            pd.DataFrame | None: The DataFrame if successful, None otherwise.
        """
        csv_content = self._download_file_content(csv_file_id)
        
        if csv_content is None:
            return None

        if not csv_content.strip():
            print("📄 CSV file is empty.")
            return pd.DataFrame()

        try:
            return pd.read_csv(StringIO(csv_content))
        except Exception as e:
            print(f"❌ Error reading CSV file: {e}")
            return None

    def update_csv_data(self, csv_file_id: str, df: pd.DataFrame) -> bool:
        """
        Updates a CSV file on OneDrive with new DataFrame data.

        Args:
            csv_file_id (str): The ID of the CSV file on OneDrive.
            df (pd.DataFrame): The DataFrame to upload.

        Returns:
            bool: True if upload successful, False otherwise.
        """
        csv_data = df.to_csv(index=False)
        return self._upload_file_content(csv_file_id, csv_data)

    def get_file_info(self, file_id: str) -> Optional[Dict[str, Any]]:
        """
        Gets information about a file on OneDrive.

        Args:
            file_id (str): The ID of the file.

        Returns:
            dict | None: File information if successful, None otherwise.
        """
        info_url = f"https://graph.microsoft.com/v1.0/users/{self.target_user}/drive/items/{file_id}"
        r_info = requests.get(info_url, headers=self.headers)

        if r_info.status_code == 200:
            return r_info.json()
        else:
            print(f"❌ Error getting file information: {r_info.status_code} - {r_info.reason}")
            return None