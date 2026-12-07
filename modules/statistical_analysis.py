
import pandas as pd
import numpy as np


def get_statistical_summary(df):
    numeric_df = df.select_dtypes(include="number")

    if numeric_df.empty:
        return pd.DataFrame()

    summary = numeric_df.describe().T

    summary["median"] = numeric_df.median()
    summary["variance"] = numeric_df.var()
    summary["skewness"] = numeric_df.skew()

    return summary.round(3)


def get_correlation_matrix(df):
    numeric_df = df.select_dtypes(include="number")

    if numeric_df.shape[1] < 2:
        return pd.DataFrame()

    return numeric_df.corr().round(3)


def detect_outliers(df, column, method="IQR"):

    series = pd.to_numeric(df[column], errors="coerce")
    valid = series.notna()

    if method == "IQR":

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        mask = valid & ((series < lower) | (series > upper))

    elif method == "Z-score":

        mean = series.mean()
        std = series.std()

        if pd.isna(std) or std == 0:
            return df.iloc[0:0].copy(), None, None

        z_scores = (series - mean) / std
        mask = valid & (z_scores.abs() > 3)

        lower = mean - 3 * std
        upper = mean + 3 * std

    else:
        raise ValueError("Unsupported outlier detection method.")

    return df.loc[mask].copy(), lower, upper


def get_monthly_trend(df, date_column, metric_column):

    temp = df[[date_column, metric_column]].copy()

    temp[date_column] = pd.to_datetime(
        temp[date_column],
        errors="coerce"
    )

    temp[metric_column] = pd.to_numeric(
        temp[metric_column],
        errors="coerce"
    )

    temp = temp.dropna(
        subset=[date_column, metric_column]
    )

    if temp.empty:
        return pd.DataFrame()

    temp["Month"] = (
        temp[date_column]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    trend = (
        temp.groupby("Month")[metric_column]
        .sum()
        .reset_index()
    )

    return trend
