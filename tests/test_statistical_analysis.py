
from modules.statistical_analysis import (
    get_statistical_summary,
    get_correlation_matrix,
    detect_outliers,
    get_monthly_trend
)


def test_statistical_summary(sample_df):
    result = get_statistical_summary(sample_df)

    assert not result.empty
    assert "mean" in result.columns
    assert "median" in result.columns


def test_correlation_matrix(sample_df):
    result = get_correlation_matrix(sample_df)

    assert not result.empty
    assert "Revenue" in result.columns
    assert result.loc["Revenue", "Revenue"] == 1.0


def test_outlier_detection():
    import pandas as pd

    df = pd.DataFrame({
        "Sales": [10, 11, 12, 13, 14, 15, 1000]
    })

    outliers, lower, upper = detect_outliers(
        df, "Sales", method="IQR"
    )

    assert len(outliers) == 1
    assert outliers.iloc[0]["Sales"] == 1000
    assert lower < upper


def test_monthly_trend(sample_df):
    result = get_monthly_trend(
        sample_df,
        "Order_Date",
        "Revenue"
    )

    assert not result.empty
    assert "Month" in result.columns
    assert "Revenue" in result.columns
