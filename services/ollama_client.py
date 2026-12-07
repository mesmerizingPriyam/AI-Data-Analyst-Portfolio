
import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma3:1b"


def generate_insights(dataset_summary):

    prompt = f"""
    You are an expert data analyst.

    Analyze the following dataset information:

    {dataset_summary}

    Provide:
    1. Important observations
    2. Trends and patterns
    3. Potential data quality issues
    4. Business insights
    5. Actionable recommendations

    Only use the information provided.
    Do not invent numerical findings.
    Clearly mention when information is insufficient.
    """

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    return response.json()["message"]["content"]
