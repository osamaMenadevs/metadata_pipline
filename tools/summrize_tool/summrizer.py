import time
from aixplain.factories import ModelFactory

class AISummaryService:
    def __init__(self, model_id="64788e666eb56313aa7ebac1"):
        self.model = ModelFactory.get(model_id)

    def describe_meeting_or_email(self, text, timeout_seconds=60):
        prompt = f"""
        Write a clear and professional description for the following meeting notes or email.
        The description should:
        - Clearly state the purpose of the meeting/email.
        - Summarize the key points discussed.
        - Highlight any decisions made and next steps.
        - Keep it concise but informative.

        Meeting/Email Content:
        {text}
        """

        # Start async request
        start_response = self.model.run_async({"text": prompt})
        print(f"Started request: {start_response}")

        start_time = time.time()

        # Poll until the request is completed or timeout
        while True:
            result = self.model.poll(start_response.url)
            print(f"Polling result: {result}")  # Debugging output

            if result.get("completed"):
                return result.get("data", "No description returned.")

            if time.time() - start_time > timeout_seconds:
                return "Error: Description request timed out."

            time.sleep(2)
