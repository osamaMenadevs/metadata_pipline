import os
import time
from aixplain.factories import ModelFactory
from config import AIXPLAIN_API_KEY, AIXPLAIN_MODEL_ID


class DescriptionService:
    def __init__(self, api_key: str, model_id: str = "64788e666eb56313aa7ebac1"):
        """
        Service to generate professional descriptions of meeting notes or emails.

        Args:
            api_key (str): aiXplain API key
            model_id (str): aiXplain model ID (default: Facet summarization model)
        """
        self.api_key = AIXPLAIN_API_KEY
        self.model_id = AIXPLAIN_MODEL_ID
        os.environ["AIXPLAIN_API_KEY"] = self.api_key
        self.model = ModelFactory.get(self.model_id)

        try:
            self.model = ModelFactory.get(self.model_id)
            print(f"✅ Loaded model: {self.model_id}")
        except Exception as e:
            raise RuntimeError(f"Failed to load model '{self.model_id}': {e}")

    def generate_description(self, text: str, timeout_seconds: int = 60) -> dict:
        """
        Generates a professional description from meeting notes or email content.

        Args:
            text (str): Raw meeting notes or email content
            timeout_seconds (int): Max seconds to wait while polling (default: 60)

        Returns:
            dict: Result with keys: success, description, error, raw_response, debug_info
        """
        prompt = f"""Please provide a professional summary of the following meeting notes or email content:

{text}

Summary format:
- Purpose: [Brief description of the meeting/email purpose]
- Key Points: [Main discussion items]
- Decisions: [Any decisions made]
- Next Steps: [Action items and follow-ups]"""

        try:
            start_response = self.model.run_async({"text": prompt})
        except Exception as e:
            return {"success": False, "error": f"Failed to start async run: {e}", "description": ""}

        start_time = time.time()
        poll_count = 0

        while True:
            poll_count += 1
            try:
                result = self.model.poll(start_response.url)
            except Exception as e:
                return {"success": False, "error": f"Polling failed: {e}", "description": ""}

            if result.get("completed"):
                try:
                    data = result.get("data")
                    description = ""

                    if isinstance(data, dict):
                        description = data.get("text") or data.get("output") or str(data)
                    elif isinstance(data, str):
                        description = data
                    else:
                        description = str(data) if data else ""

                    if not description.strip():
                        return {
                            "success": False,
                            "error": "Model returned empty description",
                            "description": "",
                            "raw_response": result,
                        }

                    return {
                        "success": True,
                        "error": "",
                        "description": description.strip(),
                        "raw_response": result,
                        "debug_info": {
                            "poll_count": poll_count,
                            "processing_time": time.time() - start_time,
                        },
                    }

                except Exception as e:
                    return {"success": False, "error": f"Failed to process result: {e}", "description": ""}

            if time.time() - start_time > timeout_seconds:
                return {
                    "success": False,
                    "error": f"Description request timed out after {timeout_seconds} seconds.",
                    "description": "",
                    "debug_info": {
                        "poll_count": poll_count,
                        "timeout_reached": True,
                    },
                }

            time.sleep(2)
