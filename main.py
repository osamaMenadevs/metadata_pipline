import time
import csv
import os
from tools.checker.o365 import get_account
from tools.checker.email_checker import EmailChecker
from tools.checker.calendar_checker import CalendarChecker

from tools.emails.email_service import EmailService
from tools.meetings.meeting_service import MeetingService
from tools.describer_utility import DescriptionService

# ---------------- INIT SERVICES ----------------
account = get_account()
email_checker = EmailChecker(account)
calendar_checker = CalendarChecker(account)

email_service = EmailService()
meeting_service = MeetingService()
describer = DescriptionService(api_key=os.getenv("AIXPLAIN_API_KEY"))

# ---------------- FILE PATHS ----------------
EMAILS_CSV = "emails.csv"
MEETINGS_CSV = "meetings.csv"

# ---------------- HELPERS ----------------
def append_to_csv(file_path, data_dict, fieldnames):
    file_exists = os.path.isfile(file_path)

    with open(file_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(data_dict)

# ---------------- MAIN LOOP ----------------
def main_loop(interval_seconds=60):
    print("🚀 Flow started...")
    while True:
        # ----------- EMAIL CHECK -----------
        new_emails = email_checker.check_new_emails()
        for email in new_emails:
            print(f"📧 New Email Found: {email}")

            # get full email details
            details = email_service.get_email_details(mail_id=email_checker.last_seen_email_id)
            body_text = email_service.extract_plain_text_body(details)

            # summarize
            summary = describer.generate_description(body_text)

            row = {
                "id": email_checker.last_seen_email_id,
                "from": details.get("sender"),
                "to": details.get("toRecipients"),
                "received": details.get("receivedDateTime"),
                "attachments": details.get("attachments"),
                "summary": summary.get("description", "N/A"),
            }
            email
            append_to_csv(EMAILS_CSV, row, fieldnames=row.keys())

        # ----------- MEETING CHECK -----------
        new_events = calendar_checker.check_new_events()
        for event in new_events:
            print(f"📅 New Meeting Found: {event}")

            details = meeting_service.get_meeting_details(meeting_id=calendar_checker.last_seen_event_id)
            preview_text = details.get("Preview", "")

            summary = describer.generate_description(preview_text)

            row = {
                "id": details.get("Meeting ID"),
                "subject": details.get("Subject"),
                "start": details.get("Starts"),
                "end": details.get("Ends"),
                "organizer": details.get("Organizer"),
                "attendees": details.get("Attendees"),
                "summary": summary.get("description", "N/A"),
            }
            append_to_csv(MEETINGS_CSV, row, fieldnames=row.keys())

        print("⏳ Waiting for next check...")
        time.sleep(interval_seconds)


if __name__ == "__main__":
    main_loop(60)  # check every 60 seconds
