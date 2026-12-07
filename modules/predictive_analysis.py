
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


def train_prediction_model(
    df,
    target_column,
    feature_columns,
    model_name="Random Forest",
    test_size=0.2
):
    data = df[feature_columns + [target_column]].copy()

    data[target_column] = pd.to_numeric(
        data[target_column], errors="coerce"
    )

    data = data.dropna(subset=[target_column])

    if len(data) < 10:
        raise ValueError("At least 10 valid records are required.")

    X = data[feature_columns]
    y = data[target_column]

    numeric_columns = X.select_dtypes(include="number").columns.tolist()
    categorical_columns = [
        col for col in feature_columns
        if col not in numeric_columns
    ]

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_columns),
        ("categorical", categorical_pipeline, categorical_columns)
    ])

    if model_name == "Linear Regression":
        model = LinearRegression()
    else:
        model = RandomForestRegressor(
            n_estimators=200,
            random_state=42
        )

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=test_size,
        random_state=42
    )

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    results = pd.DataFrame({
        "Actual": y_test.values,
        "Predicted": predictions
    })

    metrics = {
        "MAE": mean_absolute_error(y_test, predictions),
        "RMSE": mean_squared_error(y_test, predictions) ** 0.5,
        "R2 Score": r2_score(y_test, predictions)
    }

    return pipeline, results, metrics
