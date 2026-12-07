
import json
import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma3:1b"


def generate_dashboard_plan(df, business_goal):
    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    categorical_columns = [
        col for col in df.columns
        if col not in numeric_columns
        and df[col].nunique(dropna=True) <= 30
    ]

    date_columns = [
        col for col in df.columns
        if "date" in col.lower() or "time" in col.lower()
    ]

    schema = {
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "date_columns": date_columns,
        "sample_data": df.head(3).to_json(
            orient="records",
            date_format="iso"
        )
    }

    prompt = f"""
You are an expert business intelligence analyst.

Analyze this dataset and recommend a useful dashboard.

Business objective:
{business_goal}

Dataset information:
{json.dumps(schema)}

Return ONLY valid JSON in this exact structure:

{{
  "dashboard_title": "Dashboard title",
  "kpis": [
    {{
      "column": "numeric column",
      "aggregation": "sum",
      "label": "KPI label"
    }}
  ],
  "charts": [
    {{
      "type": "bar",
      "x": "categorical column",
      "y": "numeric column",
      "aggregation": "sum",
      "title": "Chart title"
    }}
  ]
}}

Rules:
- Recommend 2 to 4 KPIs.
- Recommend 2 to 4 charts.
- Allowed KPI aggregations: sum, mean.
- Allowed chart types: bar, line, histogram, scatter.
- Bar and line charts require categorical/date x and numeric y.
- Histogram requires a numeric x. Set y to null.
- Scatter requires numeric x and numeric y.
- Use only columns that exist in the supplied dataset.
- Do not recommend ID columns as business KPIs.
- Do not include Python code or explanations.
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

    content = response.json()["message"]["content"]
    plan = json.loads(content)

    return validate_dashboard_plan(plan, df)


def validate_dashboard_plan(plan, df):
    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    valid_kpis = []

    for kpi in plan.get("kpis", []):
        column = kpi.get("column")
        aggregation = kpi.get("aggregation")

        if (
            column in numeric_columns
            and aggregation in ["sum", "mean"]
        ):
            valid_kpis.append(kpi)

    valid_charts = []

    for chart in plan.get("charts", []):
        chart_type = chart.get("type")
        x = chart.get("x")
        y = chart.get("y")

        if chart_type == "histogram":
            if x in numeric_columns:
                valid_charts.append(chart)

        elif chart_type == "scatter":
            if x in numeric_columns and y in numeric_columns:
                valid_charts.append(chart)

        elif chart_type in ["bar", "line"]:
            if x in df.columns and y in numeric_columns:
                valid_charts.append(chart)

    if not valid_kpis and not valid_charts:
        raise ValueError(
            "AI could not generate a valid dashboard. Try another business objective."
        )

    return {
        "dashboard_title": str(
            plan.get("dashboard_title", "AI Business Dashboard")
        ),
        "kpis": valid_kpis,
        "charts": valid_charts
    }
