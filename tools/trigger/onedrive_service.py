from utils.formatters import format_datetime

class OneDriveService:
    def __init__(self, account):
        self.drive = account.storage().get_default_drive()
        self.last_seen_file_id = None
        self.last_seen_shared_id = None

    def check_new_files(self):
        items = self.drive.get_items(limit=1, order_by='lastModifiedDateTime desc')
        new_files = []

        for item in items:
            if self.last_seen_file_id is None:
                self.last_seen_file_id = item.object_id
            elif item.object_id != self.last_seen_file_id:
                file_data = {
                    "name": item.name,
                    "modified": format_datetime(item.last_modified_datetime),
                    "web_url": item.web_url
                }
                new_files.append(file_data)
                self.last_seen_file_id = item.object_id

        return new_files

    def check_shared_files(self):
        shared_items = self.drive.get_shared_with_me(limit=1)
        shared_files = []

        for shared_item in shared_items:
            item_data = {
                "id": shared_item.object_id,
                "name": shared_item.name,
                "web_url": shared_item.web_url,
                "modified_datetime": format_datetime(shared_item.modified)
            }
            shared_files.append(item_data)

        return shared_files
