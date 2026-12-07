
def clean_data(df, missing_strategy="mean", remove_duplicates=True):
    cleaned_df = df.copy()

    original_rows = len(cleaned_df)

    if remove_duplicates:
        cleaned_df = cleaned_df.drop_duplicates()

    for column in cleaned_df.columns:
        if cleaned_df[column].isnull().any():

            if missing_strategy == "drop":
                cleaned_df = cleaned_df.dropna(subset=[column])

            elif missing_strategy == "mean":
                if cleaned_df[column].dtype.kind in "iuf":
                    cleaned_df[column] = cleaned_df[column].fillna(
                        cleaned_df[column].mean()
                    )
                else:
                    cleaned_df[column] = cleaned_df[column].fillna("Unknown")

            elif missing_strategy == "median":
                if cleaned_df[column].dtype.kind in "iuf":
                    cleaned_df[column] = cleaned_df[column].fillna(
                        cleaned_df[column].median()
                    )
                else:
                    cleaned_df[column] = cleaned_df[column].fillna("Unknown")

            elif missing_strategy == "mode":
                mode = cleaned_df[column].mode()
                if not mode.empty:
                    cleaned_df[column] = cleaned_df[column].fillna(mode.iloc[0])

    return cleaned_df, original_rows - len(cleaned_df)
