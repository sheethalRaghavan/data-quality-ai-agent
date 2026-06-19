import pandas as pd


def analyze_data_quality(df: pd.DataFrame) -> dict:
    """
    Analyze basic data quality issues in the uploaded dataset.
    """

    total_rows = len(df)
    total_columns = len(df.columns)

    missing_values = df.isnull().sum()
    missing_summary = missing_values[missing_values > 0].to_dict()

    duplicate_rows = df.duplicated().sum()

    data_types = df.dtypes.astype(str).to_dict()

    quality_score = 100

    if missing_summary:
        quality_score -= min(30, len(missing_summary) * 10)

    if duplicate_rows > 0:
        quality_score -= min(20, duplicate_rows * 5)

    quality_score = max(0, quality_score)

    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "missing_summary": missing_summary,
        "duplicate_rows": int(duplicate_rows),
        "data_types": data_types,
        "quality_score": quality_score
    }