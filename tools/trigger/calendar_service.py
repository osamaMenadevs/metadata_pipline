from utils.formatters import format_datetime

class CalendarService:
    def __init__(self, account):
        self.calendar = account.schedule().get_default_calendar()
        self.last_seen_event_id = None

    def check_new_events(self):
        events = self.calendar.get_events(limit=1, order_by='start/dateTime desc', include_recurring=False)
        new_events = []

        for event in events:
            if self.last_seen_event_id is None:
                self.last_seen_event_id = event.object_id
            elif event.object_id != self.last_seen_event_id:
                event_data = {
                    "title": event.subject,
                    "start_time": format_datetime(event.start)
                }
                new_events.append(event_data)
                self.last_seen_event_id = event.object_id

        return new_events
