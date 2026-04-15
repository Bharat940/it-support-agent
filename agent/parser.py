import os
import json
from google import genai                    
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Client initialization
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# System prompt for the AI model to understand the user's request and convert it into a structured JSON object
SYSTEM_PROMPT = """
You are an IT support automation assistant.
Parse the user's natural language request into a structured JSON action object.

Supported actions and required params:
- create_user: { "email": str, "role": str }
- reset_password: { "email": str }
- deactivate_user: { "email": str }
- delete_user: { "email": str }
- assign_license: { "email": str, "license": str }
- check_and_create_user: { "email": str, "role": str }
- conditional_create_and_assign: { "email": str, "role": str, "license": str }

Return ONLY a valid JSON object. No explanation. No markdown. No backticks.
Example: {"action": "create_user", "params": {"email": "john@company.com", "role": "admin"}}
"""

# Function to parse the user's request into a structured JSON object
async def parse_intent(user_input: str) -> dict:
    full_prompt = SYSTEM_PROMPT.strip() + "\n\nUser request: " + user_input

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=full_prompt,
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=256,
                response_mime_type="application/json",
            )
        )
    except Exception as e:
        if "503" in str(e):
            raise Exception("The AI model is currently experiencing high demand. Please try again in a moment.")
        raise Exception(f"AI service connection failed: {e}")

    # Sometimes the model refuses to output anything for totally unsupported requests 
    # to avoid breaking the JSON schema, resulting in None or empty string.
    if getattr(response, "text", None) is None:
        return {"action": "unknown_action", "params": {}}

    raw = response.text.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    
    if not raw:
        return {"action": "unknown_action", "params": {}}

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"action": "unknown_action", "params": {}}
