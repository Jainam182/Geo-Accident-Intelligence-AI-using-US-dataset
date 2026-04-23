from groq import Groq
import json

GROQ_API_KEY = "Your_API_Key"
client = Groq(api_key=GROQ_API_KEY)

def convert_nl_to_filter(user_query):

    prompt = f"""
You convert natural language queries into structured JSON filters.

User Query:
"{user_query}"

Available columns:
- Severity (1-4)
- Weather_Condition (string)
- Hour (0-23)

Return ONLY valid JSON like this:

{{
  "severity_min": 3,
  "weather_contains": "Rain",
  "hour_range": [20, 23]
}}

If something is not mentioned, return null for it.
Do not explain anything.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    content = response.choices[0].message.content.strip()

    try:
        return json.loads(content)
    except:
        return None