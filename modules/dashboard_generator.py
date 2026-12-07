
import pandas as pd
import plotly.express as px


def detect_columns(df):

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = [
        col for col in df.columns
        if (
            df[col].dtype == "object"
            or isinstance(df[col].dtype, pd.CategoricalDtype)
        )
        and df[col].nunique() <= 30
    ]

    date_columns = []

    for col in df.columns:
        if "date" in col.lower() or "time" in col.lower():
            converted = pd.to_datetime(df[col], errors="coerce")

            if converted.notna().mean() >= 0.8:
                date_columns.append(col)

    return numeric_columns, categorical_columns, date_columns


def generate_kpis(df, numeric_columns):

    kpis = []

    keywords = [
        "revenue", "sales", "profit", "amount",
        "quantity", "price"
    ]

    selected_columns = sorted(
        numeric_columns,
        key=lambda col: any(
            word in col.lower() for word in keywords
        ),
        reverse=True
    )

    for col in selected_columns[:4]:

        kpis.append({
            "name": f"Total {col}",
            "value": df[col].sum()
        })

    return kpis


def generate_charts(df):

    numeric, categorical, dates = detect_columns(df)

    charts = []

    # CATEGORY-WISE BAR CHART
    if categorical and numeric:

        category = categorical[0]
        metric = numeric[0]

        grouped = (
            df.groupby(category, dropna=False)[metric]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

        fig = px.bar(
            grouped,
            x=category,
            y=metric,
            title=f"{metric} by {category}"
        )

        charts.append(fig)

    # DATE-WISE TREND
    if dates and numeric:

        date_col = dates[0]
        metric = numeric[0]

        temp = df[[date_col, metric]].copy()
        temp[date_col] = pd.to_datetime(
            temp[date_col],
            errors="coerce"
        )

        temp = temp.dropna(subset=[date_col])

        trend = (
            temp.set_index(date_col)[metric]
            .resample("MS")
            .sum()
            .reset_index()
        )

        fig = px.line(
            trend,
            x=date_col,
            y=metric,
            markers=True,
            title=f"Monthly {metric} Trend"
        )

        charts.append(fig)

    # NUMERICAL DISTRIBUTION
    if numeric:

        fig = px.histogram(
            df,
            x=numeric[0],
            title=f"Distribution of {numeric[0]}"
        )

        charts.append(fig)

    # NUMERICAL CORRELATION
    if len(numeric) >= 2:

        fig = px.scatter(
            df,
            x=numeric[0],
            y=numeric[1],
            title=f"{numeric[0]} vs {numeric[1]}"
        )

        charts.append(fig)

    return charts
