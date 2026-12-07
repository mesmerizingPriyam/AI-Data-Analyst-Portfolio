import pandas as pd


def generate_profile(df):
    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "duplicates": int(df.duplicated().sum()),
        "missing_values": df.isnull().sum(),
        "data_types": df.dtypes.astype(str),
        "summary": df.describe(include="all").transpose()
    }