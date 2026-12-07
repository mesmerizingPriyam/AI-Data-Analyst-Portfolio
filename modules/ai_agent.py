
import json
import requests

from modules.query_planner import generate_query_plan
from modules.query_validator import validate_query_plan
from modules.query_engine import execute_query
from modules.answer_generator import explain_result
from modules.ai_dashboard import generate_dashboard_plan
from modules.statistical_analysis import (
    get_statistical_summary,
    get_correlation_matrix
)
from services.ollama_client import generate_insights


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma3:1b"



def choose_agent_action(question, df):

    prompt = f"""
You are the decision-making engine of an AI Data Analyst.

Choose the most suitable action for the user's request.

Available actions:
1. query - Calculate totals, averages, counts, minimums, maximums,
   rankings or correlations.
2. insights - Explain dataset patterns and business findings.
3. dashboard - Recommend KPIs and visualizations.
4. statistics - Generate descriptive statistics and correlations.

User question:
{question}

Dataset columns:
{df.columns.tolist()}

Dataset rows: {len(df)}

Return ONLY JSON:
{{
    "action": "statistics",
    "reason": "Short explanation"
}}

Choose exactly one action from the available actions.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "format": "json",
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    response_data = response.json()

    message = response_data.get("message")

    if not isinstance(message, dict):
        raise ValueError(
            f"Invalid Ollama message response: {response_data}"
        )

    content = message.get("content")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Ollama returned empty content.")

    try:
        decision = json.loads(content)
    except json.JSONDecodeError:
        raise ValueError(
            f"Ollama returned invalid JSON: {content}"
        )

    if not isinstance(decision, dict):
        raise ValueError(
            f"Expected JSON object, received: {decision}"
        )

    allowed_actions = [
        "query",
        "insights",
        "dashboard",
        "statistics"
    ]

    action = decision.get("action")

    if action not in allowed_actions:
        raise ValueError(
            f"Invalid action selected by AI: {action}"
        )

    return {
        "action": action,
        "reason": decision.get("reason") or "No reason provided."
    }



def run_data_analyst_agent(df, question):

    decision = choose_agent_action(question, df)

    action = decision["action"]

    if action == "query":

        plan = generate_query_plan(df, question)

        validated_plan = validate_query_plan(df, plan)

        result = execute_query(df, validated_plan)

        explanation = explain_result(question, result)

        return {
            "action": action,
            "reason": decision["reason"],
            "result": result,
            "explanation": explanation
        }

    elif action == "insights":

        dataset_summary = f"""
        Dataset shape: {df.shape}

        Dataset columns:
        {df.dtypes.to_string()}

        Statistical summary:
        {df.describe(include="all").to_string()}

        Sample records:
        {df.head(5).to_string()}

        User question:
        {question}
        """

        result = generate_insights(dataset_summary)

        return {
            "action": action,
            "reason": decision["reason"],
            "result": result,
            "explanation": result
        }

    elif action == "dashboard":

        result = generate_dashboard_plan(df, question)

        return {
            "action": action,
            "reason": decision["reason"],
            "result": result,
            "explanation": "AI generated a validated dashboard plan."
        }

    elif action == "statistics":

        result = {
            "summary": get_statistical_summary(df),
            "correlation": get_correlation_matrix(df)
        }

        return {
            "action": action,
            "reason": decision["reason"],
            "result": result,
            "explanation": "Statistical analysis completed."
        }
