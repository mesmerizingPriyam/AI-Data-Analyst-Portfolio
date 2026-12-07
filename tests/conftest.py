
import pandas as pd
import pytest


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "Order_Date": pd.date_range(
            start="2026-01-01",
            periods=20,
            freq="D"
        ),
        "Region": [
            "North", "South", "East", "West"
        ] * 5,
        "Category": [
            "Electronics", "Furniture"
        ] * 10,
        "Quantity": list(range(1, 21)),
        "Revenue": [
            100, 200, 150, 300, 250,
            350, 400, 450, 500, 550,
            600, 650, 700, 750, 800,
            850, 900, 950, 1000, 1050
        ],
        "Profit": [
            20, 40, 30, 60, 50,
            70, 80, 90, 100, 110,
            120, 130, 140, 150, 160,
            170, 180, 190, 200, 210
        ]
    })


@pytest.fixture
def sample_df_with_missing():
    return pd.DataFrame({
        "Sales": [100, 200, None, 400, 500],
        "Quantity": [1, 2, 3, None, 5]
    })
