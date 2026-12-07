
from modules.predictive_analysis import train_prediction_model


def test_random_forest_prediction(sample_df):

    model, results, metrics = train_prediction_model(
        df=sample_df,
        target_column="Profit",
        feature_columns=[
            "Quantity",
            "Region",
            "Category"
        ],
        model_name="Random Forest",
        test_size=0.2
    )

    assert model is not None
    assert not results.empty
    assert "Actual" in results.columns
    assert "Predicted" in results.columns

    assert "MAE" in metrics
    assert "RMSE" in metrics
    assert "R2 Score" in metrics

    assert metrics["MAE"] >= 0
    assert metrics["RMSE"] >= 0


def test_linear_regression_prediction(sample_df):

    model, results, metrics = train_prediction_model(
        df=sample_df,
        target_column="Profit",
        feature_columns=["Quantity", "Revenue"],
        model_name="Linear Regression",
        test_size=0.2
    )

    assert model is not None
    assert len(results) > 0
    assert metrics["MAE"] >= 0
