import pandas as pd


def detect_columns_for_visuals(df: pd.DataFrame) -> dict:
    """
    Detect numeric, categorical, and date columns for automatic business visuals.
    """

    numeric_columns = df.select_dtypes(include=["int64", "float64"]).columns.tolist()
    categorical_columns = df.select_dtypes(include=["object", "category"]).columns.tolist()
    date_columns = df.select_dtypes(include=["datetime64[ns]", "datetime64[ns, UTC]"]).columns.tolist()

    return {
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "date_columns": date_columns
    }


def get_top_category_summary(df: pd.DataFrame, category_col: str) -> pd.DataFrame:
    """
    Return top 10 values for a categorical column.
    """

    summary_df = (
        df[category_col]
        .value_counts()
        .head(10)
        .reset_index()
    )

    summary_df.columns = [category_col, "Count"]

    return summary_df


def get_numeric_by_category_summary(
    df: pd.DataFrame,
    category_col: str,
    numeric_col: str
) -> pd.DataFrame:
    """
    Return numeric total by category.
    """

    summary_df = (
        df.groupby(category_col, dropna=False)[numeric_col]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    return summary_df


def get_time_trend_summary(
    df: pd.DataFrame,
    date_col: str,
    numeric_col: str
) -> pd.DataFrame:
    """
    Return monthly trend for a numeric column.
    """

    temp_df = df.copy()
    temp_df[date_col] = pd.to_datetime(temp_df[date_col], errors="coerce")
    temp_df = temp_df.dropna(subset=[date_col])

    temp_df["Month"] = temp_df[date_col].dt.to_period("M").astype(str)

    trend_df = (
        temp_df.groupby("Month")[numeric_col]
        .sum()
        .reset_index()
        .sort_values("Month")
    )

    return trend_df


def get_numeric_summary(df: pd.DataFrame, numeric_columns: list) -> pd.DataFrame:
    """
    Return summary statistics for numeric columns.
    """

    if not numeric_columns:
        return pd.DataFrame()

    summary_df = df[numeric_columns].describe().T.reset_index()
    summary_df = summary_df.rename(columns={"index": "Column"})

    return summary_df