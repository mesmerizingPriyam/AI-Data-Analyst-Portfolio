
import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma3:1b"


def explain_result(question, result):

    prompt = f"""
You are a professional business data analyst.

User question:
{question}

Calculated result from Python:
{result}

Explain the result clearly in simple business language.

Rules:
- Do not change numerical values.
- Do not invent findings.
- Be concise.
- Mention limitations if necessary.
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
