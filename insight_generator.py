import pandas as pd


def generate_basic_insights(df: pd.DataFrame) -> list:
    """
    Generate simple business insights from numeric and categorical columns.
    """

    insights = []

    numeric_columns = df.select_dtypes(include=["int64", "float64"]).columns.tolist()
    categorical_columns = df.select_dtypes(include=["object"]).columns.tolist()

    for col in numeric_columns:
        total_value = df[col].sum()
        avg_value = df[col].mean()

        insights.append(f"Total {col} is {total_value:,.2f}.")
        insights.append(f"Average {col} is {avg_value:,.2f}.")

    for col in categorical_columns:
        if df[col].nunique() <= 20 and df[col].dropna().shape[0] > 0:
            top_value = df[col].value_counts().idxmax()
            top_count = df[col].value_counts().max()
            insights.append(f"Most common {col} is '{top_value}' with {top_count} records.")

    return insights


def generate_recommendations(quality_result: dict) -> list:
    """
    Generate recommendations based on data quality results.
    """

    recommendations = []

    if quality_result["missing_summary"]:
        recommendations.append("Handle missing values before using this data in Power BI or reporting.")

    if quality_result["duplicate_rows"] > 0:
        recommendations.append("Remove duplicate rows to avoid wrong totals in dashboard visuals.")

    if quality_result["quality_score"] >= 90:
        recommendations.append("Data quality looks good for initial analysis.")
    elif quality_result["quality_score"] >= 70:
        recommendations.append("Data is usable, but cleaning is recommended before final reporting.")
    else:
        recommendations.append("Data quality is poor. Clean the dataset before analysis.")

    return recommendations