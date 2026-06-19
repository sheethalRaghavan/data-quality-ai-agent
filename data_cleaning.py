import pandas as pd


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, list]:
    """
    Perform safe automatic cleaning on the dataset.
    Returns cleaned dataframe and list of cleaning actions performed.
    """

    cleaned_df = df.copy()
    cleaning_steps = []

    original_rows = len(cleaned_df)
    original_columns = len(cleaned_df.columns)

    # 1. Remove fully empty rows
    before_rows = len(cleaned_df)
    cleaned_df = cleaned_df.dropna(how="all")
    removed_empty_rows = before_rows - len(cleaned_df)

    if removed_empty_rows > 0:
        cleaning_steps.append(f"Removed {removed_empty_rows} fully empty row(s).")

    # 2. Remove fully empty columns
    before_columns = len(cleaned_df.columns)
    cleaned_df = cleaned_df.dropna(axis=1, how="all")
    removed_empty_columns = before_columns - len(cleaned_df.columns)

    if removed_empty_columns > 0:
        cleaning_steps.append(f"Removed {removed_empty_columns} fully empty column(s).")

    # 3. Clean column names
    old_columns = cleaned_df.columns.tolist()

    cleaned_df.columns = (
        cleaned_df.columns
        .astype(str)
        .str.strip()
        .str.replace(" ", "_")
        .str.replace("-", "_")
        .str.replace("/", "_")
    )

    new_columns = cleaned_df.columns.tolist()

    if old_columns != new_columns:
        cleaning_steps.append("Standardized column names by trimming spaces and replacing spaces/special separators with underscores.")

    # 4. Trim extra spaces in text columns
    text_columns = cleaned_df.select_dtypes(include=["object"]).columns.tolist()

    for col in text_columns:
        cleaned_df[col] = cleaned_df[col].astype(str).str.strip()

    if text_columns:
        cleaning_steps.append(f"Trimmed extra spaces from {len(text_columns)} text column(s).")

    # 5. Convert numeric-looking text columns to numeric
    converted_numeric_columns = []

    for col in cleaned_df.columns:
        if cleaned_df[col].dtype == "object":
            converted_series = pd.to_numeric(cleaned_df[col], errors="coerce")

            non_null_original = cleaned_df[col].replace("nan", pd.NA).notna().sum()
            non_null_converted = converted_series.notna().sum()

            if non_null_original > 0 and non_null_converted / non_null_original >= 0.8:
                cleaned_df[col] = converted_series
                converted_numeric_columns.append(col)

    if converted_numeric_columns:
        cleaning_steps.append(
            f"Converted numeric-looking text columns to numbers: {', '.join(converted_numeric_columns)}."
        )

    # 6. Try converting date-like columns
    converted_date_columns = []

    for col in cleaned_df.columns:
        col_lower = col.lower()

        if "date" in col_lower or "time" in col_lower:
            converted_dates = pd.to_datetime(cleaned_df[col], errors="coerce")

            if converted_dates.notna().sum() > 0:
                cleaned_df[col] = converted_dates
                converted_date_columns.append(col)

    if converted_date_columns:
        cleaning_steps.append(
            f"Converted date-like columns to datetime: {', '.join(converted_date_columns)}."
        )

    # 7. Remove exact duplicate rows
    before_rows = len(cleaned_df)
    cleaned_df = cleaned_df.drop_duplicates()
    removed_duplicates = before_rows - len(cleaned_df)

    if removed_duplicates > 0:
        cleaning_steps.append(f"Removed {removed_duplicates} exact duplicate row(s).")

    # 8. Fill missing values safely
    numeric_columns = cleaned_df.select_dtypes(include=["int64", "float64"]).columns.tolist()
    text_columns = cleaned_df.select_dtypes(include=["object"]).columns.tolist()

    filled_numeric_columns = []
    filled_text_columns = []

    for col in numeric_columns:
        if cleaned_df[col].isnull().sum() > 0:
            median_value = cleaned_df[col].median()
            cleaned_df[col] = cleaned_df[col].fillna(median_value)
            filled_numeric_columns.append(col)

    for col in text_columns:
        if cleaned_df[col].isnull().sum() > 0:
            cleaned_df[col] = cleaned_df[col].fillna("Unknown")
            filled_text_columns.append(col)

    if filled_numeric_columns:
        cleaning_steps.append(
            f"Filled missing numeric values using median for: {', '.join(filled_numeric_columns)}."
        )

    if filled_text_columns:
        cleaning_steps.append(
            f"Filled missing text values with 'Unknown' for: {', '.join(filled_text_columns)}."
        )

    if not cleaning_steps:
        cleaning_steps.append("No major cleaning actions were required.")

    final_rows = len(cleaned_df)
    final_columns = len(cleaned_df.columns)

    cleaning_steps.append(
        f"Final dataset shape changed from {original_rows} rows and {original_columns} columns to {final_rows} rows and {final_columns} columns."
    )

    return cleaned_df, cleaning_steps