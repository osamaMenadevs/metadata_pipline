from utils.formatters import format_datetime

class EmailService:
    def __init__(self, account):
        self.mailbox = account.mailbox()
        self.inbox = self.mailbox.inbox_folder()
        self.last_seen_email_id = None

    def check_new_emails(self):
        messages = self.inbox.get_messages(limit=1, order_by='receivedDateTime desc')
        new_emails = []

        for msg in messages:
            if self.last_seen_email_id is None:
                self.last_seen_email_id = msg.object_id
            elif msg.object_id != self.last_seen_email_id:
                email_data = {
                    "from": msg.sender.address,
                    "subject": msg.subject,
                    "received": format_datetime(msg.received)
                }
                new_emails.append(email_data)
                self.last_seen_email_id = msg.object_id

        return new_emails
