
import requests
import json


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma3:1b"


def generate_query_plan(df, question):

    schema = {
        "columns": list(df.columns),
        "data_types": {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        },
        "numeric_columns": list(
            df.select_dtypes(include="number").columns
        )
    }

    prompt = f"""
You are a data analytics query planner.

Dataset schema:
{json.dumps(schema)}

User question:
{question}

Return ONLY valid JSON.

Supported operations:
count, sum, average, minimum, maximum, top, correlation.

Required JSON format:
{{
    "operation": "sum",
    "column": "Sales",
    "group_by": null,
    "limit": 10
}}

Rules:
- Use only existing dataset columns.
- Never invent column names.
- For top/bottom category questions, use operation "top".
- For average questions, use operation "average".
- For highest or lowest single-value questions, use maximum or minimum.
- If the question cannot be answered with supported operations,
  return {{"operation": "unsupported"}}.
- Return JSON only.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            "format": "json"
        },
        timeout=180
    )

    response.raise_for_status()

    content = response.json()["message"]["content"]

    return json.loads(content)
