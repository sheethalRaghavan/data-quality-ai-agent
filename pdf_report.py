from io import BytesIO

import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak,
)


def _create_bar_chart_image(df: pd.DataFrame, x_col: str, y_col: str, title: str):
    """
    Create a matplotlib bar chart and return it as BytesIO image.
    """
    img_buffer = BytesIO()

    chart_df = df.copy()

    plt.figure(figsize=(8, 4))
    plt.bar(chart_df[x_col].astype(str), chart_df[y_col])
    plt.title(title)
    plt.xlabel(x_col)
    plt.ylabel(y_col)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(img_buffer, format="png", dpi=150)
    plt.close()

    img_buffer.seek(0)
    return img_buffer


def _create_line_chart_image(df: pd.DataFrame, x_col: str, y_col: str, title: str):
    """
    Create a matplotlib line chart and return it as BytesIO image.
    """
    img_buffer = BytesIO()

    chart_df = df.copy()

    plt.figure(figsize=(8, 4))
    plt.plot(chart_df[x_col].astype(str), chart_df[y_col], marker="o")
    plt.title(title)
    plt.xlabel(x_col)
    plt.ylabel(y_col)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(img_buffer, format="png", dpi=150)
    plt.close()

    img_buffer.seek(0)
    return img_buffer


def _table_from_dataframe(df: pd.DataFrame, max_rows: int = 10):
    """
    Convert dataframe to a ReportLab table.
    """
    if df is None or df.empty:
        return None

    small_df = df.head(max_rows).copy()
    small_df = small_df.astype(str)

    data = [small_df.columns.tolist()] + small_df.values.tolist()

    table = Table(data, repeatRows=1)

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
                ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#111827")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )

    return table


def generate_data_quality_pdf(
    uploaded_file_df: pd.DataFrame,
    quality_result: dict,
    cleaned_quality_result: dict,
    cleaning_steps: list,
    missing_df: pd.DataFrame,
    data_type_df: pd.DataFrame,
    recommendations: list,
    ai_summary: str,
) -> bytes:
    """
    Generate a data quality report PDF and return PDF bytes.
    """

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#111827"),
        spaceAfter=16,
    )

    heading_style = ParagraphStyle(
        "HeadingStyle",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=12,
        spaceAfter=8,
    )

    normal_style = ParagraphStyle(
        "NormalStyle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#111827"),
    )

    story = []

    story.append(Paragraph("Data Quality Report", title_style))
    story.append(Paragraph("Generated from Data Quality + Insight AI Agent", normal_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("Executive AI Summary", heading_style))
    story.append(Paragraph(ai_summary.replace("\n", "<br/>"), normal_style))
    story.append(Spacer(1, 12))

    overview_data = [
        ["Metric", "Before Cleaning", "After Cleaning"],
        ["Total Rows", str(quality_result["total_rows"]), str(cleaned_quality_result["total_rows"])],
        ["Total Columns", str(quality_result["total_columns"]), str(cleaned_quality_result["total_columns"])],
        ["Quality Score", f'{quality_result["quality_score"]}/100', f'{cleaned_quality_result["quality_score"]}/100'],
        ["Duplicate Rows", str(quality_result["duplicate_rows"]), str(cleaned_quality_result["duplicate_rows"])],
    ]

    overview_table = Table(overview_data, colWidths=[2.2 * inch, 1.7 * inch, 1.7 * inch])
    overview_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
            ]
        )
    )

    story.append(Paragraph("Quality Score Comparison", heading_style))
    story.append(overview_table)
    story.append(Spacer(1, 12))

    story.append(Paragraph("Uploaded Files", heading_style))
    uploaded_table = _table_from_dataframe(uploaded_file_df, max_rows=20)

    if uploaded_table:
        story.append(uploaded_table)
    else:
        story.append(Paragraph("No uploaded file details available.", normal_style))

    story.append(Spacer(1, 12))

    story.append(Paragraph("Cleaning Actions Performed", heading_style))

    for step in cleaning_steps:
        story.append(Paragraph(f"- {step}", normal_style))

    story.append(Spacer(1, 12))

    story.append(Paragraph("Missing Values", heading_style))

    if missing_df is not None and not missing_df.empty:
        story.append(_table_from_dataframe(missing_df, max_rows=30))
    else:
        story.append(Paragraph("No missing values found.", normal_style))

    story.append(Spacer(1, 12))

    story.append(Paragraph("Column Data Types", heading_style))
    data_type_table = _table_from_dataframe(data_type_df, max_rows=50)

    if data_type_table:
        story.append(data_type_table)

    story.append(Spacer(1, 12))

    story.append(Paragraph("Recommendations", heading_style))

    for rec in recommendations:
        story.append(Paragraph(f"- {rec}", normal_style))

    doc.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes


def generate_visual_summary_pdf(
    numeric_summary_df: pd.DataFrame,
    category_summary_df: pd.DataFrame,
    numeric_by_category_df: pd.DataFrame,
    trend_df: pd.DataFrame,
    category_col: str | None,
    numeric_col: str | None,
    date_col: str | None,
    trend_numeric_col: str | None,
) -> bytes:
    """
    Generate business visual summary PDF and return PDF bytes.
    """

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#111827"),
        spaceAfter=16,
    )

    heading_style = ParagraphStyle(
        "HeadingStyle",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=12,
        spaceAfter=8,
    )

    normal_style = ParagraphStyle(
        "NormalStyle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#111827"),
    )

    story = []

    story.append(Paragraph("Business Insight Visual Summary", title_style))
    story.append(Paragraph("Generated from cleaned dataset", normal_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("Numeric Column Summary", heading_style))

    numeric_table = _table_from_dataframe(numeric_summary_df, max_rows=20)

    if numeric_table:
        story.append(numeric_table)
    else:
        story.append(Paragraph("No numeric summary available.", normal_style))

    story.append(Spacer(1, 12))

    if category_summary_df is not None and not category_summary_df.empty and category_col:
        story.append(Paragraph(f"Top Category Distribution - {category_col}", heading_style))
        category_chart = _create_bar_chart_image(
            category_summary_df,
            category_col,
            "Count",
            f"Top Category Distribution - {category_col}",
        )
        story.append(Image(category_chart, width=6.5 * inch, height=3.2 * inch))
        story.append(Spacer(1, 12))

    if numeric_by_category_df is not None and not numeric_by_category_df.empty and category_col and numeric_col:
        story.append(Paragraph(f"{numeric_col} by {category_col}", heading_style))
        numeric_category_chart = _create_bar_chart_image(
            numeric_by_category_df,
            category_col,
            numeric_col,
            f"{numeric_col} by {category_col}",
        )
        story.append(Image(numeric_category_chart, width=6.5 * inch, height=3.2 * inch))
        story.append(Spacer(1, 12))

    if trend_df is not None and not trend_df.empty and date_col and trend_numeric_col:
        story.append(Paragraph(f"{trend_numeric_col} Trend by {date_col}", heading_style))
        trend_chart = _create_line_chart_image(
            trend_df,
            "Month",
            trend_numeric_col,
            f"{trend_numeric_col} Trend",
        )
        story.append(Image(trend_chart, width=6.5 * inch, height=3.2 * inch))
        story.append(Spacer(1, 12))

    doc.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes