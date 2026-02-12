import os
import requests
import json

AUTOGLM_API_KEY = os.getenv("AUTOGLM_API_KEY")
print("AutoGLM API Key loaded:", "Yes" if AUTOGLM_API_KEY else "No")

# API URL
AUTOGLM_URL = "https://api.z.ai/api/paas/v4/chat/completions"

def interpret_task(task_text):
    headers = {
        "Authorization": f"Bearer {AUTOGLM_API_KEY}" if not str(AUTOGLM_API_KEY).startswith("Bearer") else AUTOGLM_API_KEY,
        "Content-Type": "application/json"
    }

    # FIX: Indentation fixed inside the function
    # Fixed Master Prompt: Never change this again.
    prompt = f"""
You are a Human-like Android Agent. Break tasks into logical sequential steps.
RULES:
1. For Calculator/Fixed Buttons: Use action "TAP" with "text" (e.g., "5", "7", "+", "=", "AC"). Do NOT use x,y for calculator.
2. For Chrome/YouTube/General: Use action "TAP" with "x" and "y" (Scale 1000x2000).
   - Search Bar: x=500, y=250.
   - Keyboard Enter/Search: x=900, y=1850.
3. Use "TYPE" with "text" field for typing into focused fields.
4. Use "OPEN_APP" with "package" field.
5. Use "WAIT" with "seconds" field.
6. OUTPUT MUST be a valid JSON object with a "steps" array.

Example - Calculator: 
{{
  "steps": [
    {{"action": "OPEN_APP", "package": "com.google.android.calculator"}},
    {{"action": "WAIT", "seconds": 2}},
    {{"action": "TAP", "text": "5"}}
  ]
}}

Task: "{task_text}"
"""

    payload = {
        "model": "glm-4.7",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1
    }
    
    try:
        response = requests.post(AUTOGLM_URL, headers=headers, json=payload, timeout=60)

        if response.status_code != 200:
            print(f"Error Detail: {response.text}")
            raise Exception(f"AutoGLM API error: {response.status_code}")

        ai_data = response.json()
        
        # Debugging: Print exactly what AI returned
        content = ai_data['choices'][0]['message']['content']
        print("AI Output Content:", content)
        
        return ai_data
        
    except Exception as e:
        print(f"Request failed: {e}")
        return {{"error": str(e)}}