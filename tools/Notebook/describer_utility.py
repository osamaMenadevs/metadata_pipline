from aixplain.modules.model.utility_model import utility_tool, UtilityModelInput
from aixplain.enums import DataType
from aixplain.factories import ModelFactory, AgentFactory

@utility_tool(
    name="Describer",
    description="Generates a clear, professional description of meeting notes or email text.",
    inputs=[
        UtilityModelInput(name="text", type=DataType.TEXT, description="Raw meeting notes or email content to summarize/describe"),
        UtilityModelInput(name="timeout_seconds", type=DataType.NUMBER, description="Max seconds to wait while polling (default 60)"),
        UtilityModelInput(name="model_id", type=DataType.TEXT, description="aiXplain model ID to use (defaults to 64788e666eb56313aa7ebac1)")
    ]
)
def main(text: str, timeout_seconds: int = 60, model_id: str = "64788e666eb56313aa7ebac1") -> dict:
    """
    Utility entrypoint. Builds a prompt for describing meeting notes or emails,
    runs the specified model asynchronously, polls until completion or timeout,
    and returns the generated description (or an error).
    """
    import time
    import os
    os.system("pip install aixplain")

    Key = "f9dfa408668e6e70e7f732e56b389b5e5df199b1697db31a3c1168f6d38c4011"
    os.environ["AIXPLAIN_API_KEY"] = Key
    from aixplain.factories import ModelFactory
    try:
        model = ModelFactory.get(model_id)
        print(f"Successfully loaded model: {model_id}")
    except Exception as e:
        return {"success": False, "error": f"Failed to load model '{model_id}': {str(e)}", "description": ""}

    # Simplified, more direct prompt
    prompt = f"""Please provide a professional summary of the following meeting notes or email content:

{text}

Summary format:
- Purpose: [Brief description of the meeting/email purpose]
- Key Points: [Main discussion items]
- Decisions: [Any decisions made]
- Next Steps: [Action items and follow-ups]"""

    try:
        print("Starting async model run...")
        start_response = model.run_async({"text": prompt})
        print(f"Async run started, polling URL: {start_response.url}")
    except Exception as e:
        return {"success": False, "error": f"Failed to start async run: {str(e)}", "description": ""}

    start_time = time.time()
    poll_count = 0

    while True:
        poll_count += 1
        try:
            print(f"Polling attempt #{poll_count}...")
            result = model.poll(start_response.url)
            print(f"Poll result: {result}")
        except Exception as e:
            return {"success": False, "error": f"Polling failed: {str(e)}", "description": ""}

        if result.get("completed"):
            print("Model completed processing")
            try:
                data = result.get("data")
                print(f"Raw data received: {data}")
                print(f"Data type: {type(data)}")

                description = ""

                # Handle different response formats with more debugging
                if isinstance(data, dict):
                    print("Data is dictionary format")
                    if "text" in data:
                        description = data["text"]
                        print(f"Found 'text' field: {description[:100]}...")
                    elif "output" in data:
                        description = data["output"]
                        print(f"Found 'output' field: {description[:100]}...")
                    else:
                        print(f"Dictionary keys available: {list(data.keys())}")
                        description = str(data)
                elif isinstance(data, str):
                    print("Data is string format")
                    description = data
                else:
                    print(f"Unknown data format: {type(data)}")
                    description = str(data) if data is not None else ""

                print(f"Final description: {description}")

                # More lenient failure detection
                failure_indicators = ["failure", "failed", "error", "none", "null", ""]
                if not description or description.lower().strip() in failure_indicators:
                    return {
                        "success": False,
                        "error": f"Model returned empty or failure response: '{description}'",
                        "description": "",
                        "raw_response": result,
                        "debug_info": {
                            "data": data,
                            "data_type": str(type(data)),
                            "poll_count": poll_count
                        }
                    }

                return {
                    "success": True,
                    "error": "",
                    "description": description.strip(),
                    "raw_response": result,
                    "debug_info": {
                        "poll_count": poll_count,
                        "processing_time": time.time() - start_time
                    }
                }

            except Exception as e:
                return {"success": False, "error": f"Failed to process result: {str(e)}", "description": ""}

        if time.time() - start_time > timeout_seconds:
            return {
                "success": False,
                "error": f"Description request timed out after {timeout_seconds} seconds.",
                "description": "",
                "debug_info": {
                    "poll_count": poll_count,
                    "timeout_reached": True
                }
            }

        print(f"Waiting 2 seconds before next poll...")
        time.sleep(2)


# Create the utility model
describer = ModelFactory.create_utility_model(
    name="Describer",
    description="Generates professional descriptions of meeting notes or emails using an aiXplain LLM.",
    code=main
)

print("Describer utility created successfully!")