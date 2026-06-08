from typing import Any
import pandas as pd


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    output = df.copy(deep=True)
    output = output.drop_duplicates().reset_index(drop=True)

    for column in output.columns:
        if pd.api.types.is_datetime64_any_dtype(output[column]):
            continue

        if pd.api.types.is_numeric_dtype(output[column]):
            output[column] = output[column].fillna(output[column].median())
            continue

        if output[column].dtype == object:
            converted = pd.to_datetime(output[column], errors="coerce")
            if not converted.isna().all():
                output[column] = converted
                continue

            if output[column].isnull().any():
                mode_value = output[column].mode()
                fill_value = mode_value.iloc[0] if len(mode_value) else ""
                output[column] = output[column].fillna(fill_value)
    return output


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy(deep=True)
    for column in result.select_dtypes(include=["object"]).columns:
        if result[column].nunique() <= 12:
            result[column] = result[column].astype("category")

    numeric_columns = result.select_dtypes(include=["number"]).columns
    if len(numeric_columns) > 0:
        result[numeric_columns] = result[numeric_columns].apply(
            lambda series: (series - series.mean()) / (series.std(ddof=0) or 1)
        )
    return result
