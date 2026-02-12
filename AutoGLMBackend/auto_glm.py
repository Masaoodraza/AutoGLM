import os
import requests

AUTOGLM_API_KEY = os.getenv("AUTOGLM_API_KEY")
print("auto glm api key", AUTOGLM_API_KEY)
# AUTOGLM_URL = "https://api.autoglm.ai/v1/chat/completions"
AUTOGLM_URL = "https://api.z.ai/api/paas/v4/chat/completions"

def interpret_task(task_text):
    headers = {
        "Authorization": AUTOGLM_API_KEY,
        "Content-Type": "application/json"
    }

    prompt = f"""
You are an Android Automation Expert. Convert user intent into sequence of steps.

Rules:
1. DO NOT provide direct search results. Use the phone's apps to find info.
2. For searching: First OPEN_APP (com.android.chrome), then OPEN_URL with the search query.
3. For YouTube: Use package "com.google.android.youtube".
4. Output MUST be valid JSON only.

Allowed Actions & Schema:
- {{ "action": "OPEN_APP", "package": "string" }}
- {{ "action": "OPEN_URL", "url": "string" }}
- {{ "action": "WAIT", "seconds": number }}

Examples:
- "Scorecard Ind vs Aus": 
  1. OPEN_APP (com.android.chrome)
  2. OPEN_URL (https://www.google.com/search?q=ind+vs+aus+scorecard)

- "Play music on YouTube":
  1. OPEN_APP (com.google.android.youtube)
  2. OPEN_URL (https://www.youtube.com/results?search_query=music)

Task: "{task_text}"
"""

    payload = {
        "model": "glm-4.7",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    
    response = requests.post(AUTOGLM_URL, headers=headers, json=payload, timeout=60)

    if response.status_code != 200:
        raise Exception(f"AutoGLM API error: {response.status_code} - {response.text}")

    return response.json()