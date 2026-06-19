import streamlit as st
import pandas as pd

from data_quality import analyze_data_quality
from data_cleaning import clean_dataset
from insight_generator import generate_basic_insights, generate_recommendations
from ollama_summary import generate_ollama_summary, generate_chat_response
from business_visuals import (
    detect_columns_for_visuals,
    get_top_category_summary,
    get_numeric_by_category_summary,
    get_time_trend_summary,
    get_numeric_summary
)
from pdf_report import generate_data_quality_pdf, generate_visual_summary_pdf


st.set_page_config(
    page_title="Data Quality AI Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown(
    """
    <style>
    .main-title {
        font-size: 42px;
        font-weight: 800;
        color: #F8FAFC;
        margin-bottom: 5px;
    }

    .sub-title {
        font-size: 18px;
        color: #CBD5E1;
        margin-bottom: 30px;
    }

    .section-card {
        background-color: #1E293B;
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #334155;
        margin-bottom: 22px;
        box-shadow: 0px 4px 14px rgba(0, 0, 0, 0.25);
    }

    .section-heading {
        font-size: 24px;
        font-weight: 700;
        color: #F8FAFC;
        margin-bottom: 14px;
    }

    .success-box {
        background-color: #064E3B;
        padding: 14px;
        border-radius: 12px;
        border: 1px solid #10B981;
        color: #D1FAE5;
        margin-bottom: 10px;
    }

    .warning-box {
        background-color: #7F1D1D;
        padding: 14px;
        border-radius: 12px;
        border: 1px solid #EF4444;
        color: #FEE2E2;
        margin-bottom: 10px;
    }

    .insight-box {
        background-color: #1E293B;
        padding: 14px;
        border-radius: 12px;
        border: 1px solid #A78BFA;
        color: #F3E8FF;
        margin-bottom: 10px;
        line-height: 1.6;
    }

    .recommendation-box {
        background-color: #422006;
        padding: 14px;
        border-radius: 12px;
        border: 1px solid #F59E0B;
        color: #FEF3C7;
        margin-bottom: 10px;
        line-height: 1.6;
    }

    .ai-summary-box {
        background-color: #111827;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #A78BFA;
        color: #F3E8FF;
        font-size: 16px;
        line-height: 1.7;
        margin-bottom: 10px;
    }

    .metric-card {
        background-color:#111827;
        padding:20px;
        border-radius:14px;
        border:1px solid #334155;
        display:flex;
        align-items:center;
        gap:16px;
        min-height:100px;
    }

    .metric-icon {
        font-size:30px;
        padding:12px;
        border-radius:12px;
    }

    .metric-label {
        color:#CBD5E1;
        font-size:14px;
    }

    .metric-value {
        color:#F8FAFC;
        font-size:28px;
        font-weight:700;
    }

    .DataMate-welcome {
        background-color: #1E293B;
        padding: 14px;
        border-radius: 12px;
        border: 1px solid #334155;
        color: #E2E8F0;
        margin-bottom: 12px;
        line-height: 1.6;
    }

    .user-message {
        background-color: #312E81;
        padding: 12px;
        border-radius: 12px;
        color: #EEF2FF;
        margin-bottom: 10px;
        margin-left: 18px;
        line-height: 1.6;
    }

    .DataMate-message {
        background-color: #1E293B;
        padding: 12px;
        border-radius: 12px;
        border: 1px solid #334155;
        color: #E2E8F0;
        margin-bottom: 10px;
        margin-right: 18px;
        line-height: 1.6;
    }
    </style>
    """,
    unsafe_allow_html=True
)


st.markdown(
    '<div class="main-title">🤖 Data Quality + Insight AI Agent</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Upload one or more CSV/Excel files. The agent checks data quality, cleans data, creates visuals, generates AI summaries, and allows dataset Q&A.</div>',
    unsafe_allow_html=True
)


uploaded_files = st.file_uploader(
    "Upload your data files",
    type=["csv", "xlsx", "xls"],
    accept_multiple_files=True
)


if uploaded_files:
    dataframes = []

    for uploaded_file in uploaded_files:
        file_name = uploaded_file.name.lower()

        try:
            if file_name.endswith(".csv"):
                temp_df = pd.read_csv(uploaded_file)

            elif file_name.endswith(".xlsx") or file_name.endswith(".xls"):
                temp_df = pd.read_excel(uploaded_file)

            else:
                st.error(f"Unsupported file format: {uploaded_file.name}")
                st.stop()

            temp_df["Source_File"] = uploaded_file.name
            dataframes.append(temp_df)

        except Exception as e:
            st.error(f"Could not read file: {uploaded_file.name}. Error: {str(e)}")
            st.stop()

    df = pd.concat(dataframes, ignore_index=True)

    quality_result = analyze_data_quality(df)
    insights = generate_basic_insights(df)
    recommendations = generate_recommendations(quality_result)

    cleaned_df, cleaning_steps = clean_dataset(df)
    cleaned_quality_result = analyze_data_quality(cleaned_df)
    cleaned_insights = generate_basic_insights(cleaned_df)
    cleaned_recommendations = generate_recommendations(cleaned_quality_result)

    dataset_preview = cleaned_df.head(10).to_string(index=False)

    # ---------------- SIDEBAR CHATBOT ----------------
    with st.sidebar:
        st.markdown("## 💬 Ask DataMate")
        st.markdown("Your AI data assistant")
        st.markdown("---")

        if "chat_messages" not in st.session_state:
            st.session_state.chat_messages = []

        if len(st.session_state.chat_messages) == 0:
            st.markdown(
                """
                <div class="DataMate-welcome">
                👋 Hi, I'm DataMate.<br>
                Ask me anything about your uploaded dataset.
                </div>
                """,
                unsafe_allow_html=True
            )

        for message in st.session_state.chat_messages:
            if message["role"] == "user":
                st.markdown(
                    f"""
                    <div class="user-message">
                    <b>You</b><br>{message["content"]}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f"""
                    <div class="DataMate-message">
                    <b>DataMate</b><br>{message["content"]}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.markdown("---")

        with st.form("sidebar_chat_form", clear_on_submit=True):
            user_question = st.text_input(
                "Ask DataMate",
                placeholder="Ask about this dataset..."
            )
            submitted = st.form_submit_button("Send")

        if submitted and user_question:
            st.session_state.chat_messages.append(
                {
                    "role": "user",
                    "content": user_question
                }
            )

            with st.spinner("DataMate is thinking..."):
                bot_response = generate_chat_response(
                    user_question=user_question,
                    quality_result=cleaned_quality_result,
                    insights=cleaned_insights,
                    recommendations=cleaned_recommendations,
                    dataset_preview=dataset_preview
                )

            st.session_state.chat_messages.append(
                {
                    "role": "assistant",
                    "content": bot_response
                }
            )

            st.rerun()

        st.caption("⚡ Powered by local Ollama + Llama 3.2")

    # ---------------- AI SUMMARY ----------------
    with st.spinner("Generating AI summary using Ollama..."):
        ai_summary = generate_ollama_summary(
            cleaned_quality_result,
            cleaned_insights,
            cleaned_recommendations
        )

    # ---------------- DATASET OVERVIEW ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📌 Dataset Overview</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-icon" style="background-color:#1E3A8A;">📄</div>
                <div>
                    <div class="metric-label">Total Rows</div>
                    <div class="metric-value">{len(df)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-icon" style="background-color:#581C87;">🧱</div>
                <div>
                    <div class="metric-label">Total Columns</div>
                    <div class="metric-value">{len(df.columns)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-icon" style="background-color:#14532D;">🛡️</div>
                <div>
                    <div class="metric-label">Quality Score</div>
                    <div class="metric-value">{quality_result['quality_score']} / 100</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-icon" style="background-color:#7C2D12;">📁</div>
                <div>
                    <div class="metric-label">Files Uploaded</div>
                    <div class="metric-value">{len(uploaded_files)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- UPLOADED FILES ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📂 Uploaded Files</div>', unsafe_allow_html=True)

    uploaded_file_df = pd.DataFrame(
        {
            "File Name": [file.name for file in uploaded_files],
            "File Type": [file.name.split(".")[-1].upper() for file in uploaded_files]
        }
    )

    st.dataframe(uploaded_file_df, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- AUTO CLEANING SUMMARY ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">🧼 Auto Cleaning Summary</div>', unsafe_allow_html=True)

    clean_col1, clean_col2, clean_col3, clean_col4 = st.columns(4)

    with clean_col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-icon" style="background-color:#7F1D1D;">📉</div>
                <div>
                    <div class="metric-label">Before Score</div>
                    <div class="metric-value">{quality_result['quality_score']} / 100</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with clean_col2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-icon" style="background-color:#14532D;">📈</div>
                <div>
                    <div class="metric-label">After Score</div>
                    <div class="metric-value">{cleaned_quality_result['quality_score']} / 100</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with clean_col3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-icon" style="background-color:#1E3A8A;">🧾</div>
                <div>
                    <div class="metric-label">Original Rows</div>
                    <div class="metric-value">{len(df)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with clean_col4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-icon" style="background-color:#581C87;">✨</div>
                <div>
                    <div class="metric-label">Cleaned Rows</div>
                    <div class="metric-value">{len(cleaned_df)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.subheader("Cleaning Actions Performed")

    for step in cleaning_steps:
        st.markdown(
            f'<div class="recommendation-box">{step}</div>',
            unsafe_allow_html=True
        )

    st.subheader("Cleaned Data Preview")
    st.dataframe(cleaned_df.head(10), use_container_width=True)

    csv_cleaned = cleaned_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Cleaned Data as CSV",
        data=csv_cleaned,
        file_name="cleaned_data.csv",
        mime="text/csv"
    )

    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- FILE-WISE ANALYSIS ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📑 File-wise Data Quality Analysis</div>', unsafe_allow_html=True)

    for file_data in dataframes:
        source_file_name = file_data["Source_File"].iloc[0]

        file_quality_result = analyze_data_quality(file_data)
        file_insights = generate_basic_insights(file_data)
        file_recommendations = generate_recommendations(file_quality_result)

        with st.expander(f"📄 {source_file_name}", expanded=False):
            file_col1, file_col2, file_col3 = st.columns(3)

            with file_col1:
                st.metric("Rows", file_quality_result["total_rows"])

            with file_col2:
                st.metric("Columns", file_quality_result["total_columns"])

            with file_col3:
                st.metric("Quality Score", f"{file_quality_result['quality_score']} / 100")

            st.subheader("Missing Values")

            if file_quality_result["missing_summary"]:
                file_missing_df = pd.DataFrame(
                    list(file_quality_result["missing_summary"].items()),
                    columns=["Column", "Missing Count"]
                )
                st.dataframe(file_missing_df, use_container_width=True)
            else:
                st.success("No missing values found.")

            st.subheader("Duplicate Rows")
            st.write(f"Duplicate rows found: **{file_quality_result['duplicate_rows']}**")

            st.subheader("Top Insights")
            for insight in file_insights[:5]:
                st.write(f"- {insight}")

            st.subheader("Recommendations")
            for rec in file_recommendations:
                st.write(f"- {rec}")

    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- AI EXECUTIVE SUMMARY ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">🧠 AI Executive Summary</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="ai-summary-box">{ai_summary}</div>',
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- COMBINED DATA PREVIEW ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">👀 Combined Data Preview</div>', unsafe_allow_html=True)
    st.dataframe(df.head(10), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- OVERALL DATA QUALITY CHECKS ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">🧹 Overall Data Quality Checks</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Missing Values")

        if quality_result["missing_summary"]:
            missing_df = pd.DataFrame(
                list(quality_result["missing_summary"].items()),
                columns=["Column", "Missing Count"]
            )
            st.dataframe(missing_df, use_container_width=True)
        else:
            missing_df = pd.DataFrame(columns=["Column", "Missing Count"])
            st.markdown(
                '<div class="success-box">No missing values found.</div>',
                unsafe_allow_html=True
            )

    with col2:
        st.subheader("Duplicate Rows")

        if quality_result["duplicate_rows"] > 0:
            st.markdown(
                f'<div class="warning-box">Duplicate rows found: <b>{quality_result["duplicate_rows"]}</b></div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div class="success-box">No duplicate rows found.</div>',
                unsafe_allow_html=True
            )

    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- COLUMN DATA TYPES ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">🧾 Column Data Types</div>', unsafe_allow_html=True)

    data_type_df = pd.DataFrame(
        list(quality_result["data_types"].items()),
        columns=["Column", "Data Type"]
    )

    st.dataframe(data_type_df, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- BUSINESS INSIGHT VISUALS ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📈 Business Insight Visuals</div>', unsafe_allow_html=True)

    visual_columns = detect_columns_for_visuals(cleaned_df)

    numeric_columns = visual_columns["numeric_columns"]
    categorical_columns = visual_columns["categorical_columns"]
    date_columns = visual_columns["date_columns"]

    st.subheader("Detected Columns for Visuals")

    detect_col1, detect_col2, detect_col3 = st.columns(3)

    def show_column_badges(columns, empty_message):
        if columns:
            badge_html = ""
            for col in columns:
                badge_html += f"""
                <span style="
                    display:inline-block;
                    background-color:#111827;
                    color:#F8FAFC;
                    border:1px solid #A78BFA;
                    border-radius:999px;
                    padding:6px 12px;
                    margin:4px;
                    font-size:13px;
                ">{col}</span>
                """
            st.markdown(badge_html, unsafe_allow_html=True)
        else:
            st.markdown(
                f'<div class="warning-box">{empty_message}</div>',
                unsafe_allow_html=True
            )

    with detect_col1:
        st.write("**Numeric Columns**")
        show_column_badges(numeric_columns, "No numeric columns found")

    with detect_col2:
        st.write("**Categorical Columns**")
        show_column_badges(categorical_columns, "No categorical columns found")

    with detect_col3:
        st.write("**Date Columns**")
        show_column_badges(date_columns, "No date columns found")

    numeric_summary_df = pd.DataFrame()
    category_summary_df = pd.DataFrame()
    numeric_by_category_df = pd.DataFrame()
    trend_df = pd.DataFrame()

    selected_category_col = None
    selected_numeric_for_category = None
    selected_date_col = None
    selected_numeric_for_trend = None

    # Numeric Summary
    if numeric_columns:
        st.subheader("Numeric Column Summary")

        numeric_summary_df = get_numeric_summary(cleaned_df, numeric_columns)
        st.dataframe(numeric_summary_df, use_container_width=True)

    # Category Distribution Chart
    if categorical_columns:
        st.subheader("Top Category Distribution")

        selected_category_col = st.selectbox(
            "Select a categorical column",
            categorical_columns,
            key="category_distribution_col"
        )

        category_summary_df = get_top_category_summary(
            cleaned_df,
            selected_category_col
        )

        st.bar_chart(
            category_summary_df,
            x=selected_category_col,
            y="Count",
            use_container_width=True
        )

    # Numeric by Category Chart
    if categorical_columns and numeric_columns:
        st.subheader("Business Measure by Category")

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            selected_category_for_numeric = st.selectbox(
                "Select category",
                categorical_columns,
                key="numeric_by_category_col"
            )

        with chart_col2:
            selected_numeric_for_category = st.selectbox(
                "Select numeric measure",
                numeric_columns,
                key="numeric_measure_col"
            )

        numeric_by_category_df = get_numeric_by_category_summary(
            cleaned_df,
            selected_category_for_numeric,
            selected_numeric_for_category
        )

        st.bar_chart(
            numeric_by_category_df,
            x=selected_category_for_numeric,
            y=selected_numeric_for_category,
            use_container_width=True
        )

    # Time Trend Chart
    if date_columns and numeric_columns:
        st.subheader("Time Trend Analysis")

        trend_col1, trend_col2 = st.columns(2)

        with trend_col1:
            selected_date_col = st.selectbox(
                "Select date column",
                date_columns,
                key="trend_date_col"
            )

        with trend_col2:
            selected_numeric_for_trend = st.selectbox(
                "Select numeric measure for trend",
                numeric_columns,
                key="trend_numeric_col"
            )

        trend_df = get_time_trend_summary(
            cleaned_df,
            selected_date_col,
            selected_numeric_for_trend
        )

        if not trend_df.empty:
            st.line_chart(
                trend_df,
                x="Month",
                y=selected_numeric_for_trend,
                use_container_width=True
            )
        else:
            st.info("Not enough valid date values to create a trend chart.")

    if not numeric_columns and not categorical_columns and not date_columns:
        st.info("No suitable columns found for automatic visuals.")

    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- BASIC INSIGHTS ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📊 Overall Basic Insights</div>', unsafe_allow_html=True)

    for insight in cleaned_insights:
        st.markdown(
            f'<div class="insight-box">{insight}</div>',
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- PDF REPORT DOWNLOADS ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📄 Download Reports</div>', unsafe_allow_html=True)

    data_quality_pdf = generate_data_quality_pdf(
        uploaded_file_df=uploaded_file_df,
        quality_result=quality_result,
        cleaned_quality_result=cleaned_quality_result,
        cleaning_steps=cleaning_steps,
        missing_df=missing_df,
        data_type_df=data_type_df,
        recommendations=cleaned_recommendations,
        ai_summary=ai_summary
    )

    st.download_button(
        label="⬇️ Download Data Quality Report PDF",
        data=data_quality_pdf,
        file_name="data_quality_report.pdf",
        mime="application/pdf"
    )

    st.markdown("<br>", unsafe_allow_html=True)

    visual_summary_pdf = generate_visual_summary_pdf(
        numeric_summary_df=numeric_summary_df,
        category_summary_df=category_summary_df,
        numeric_by_category_df=numeric_by_category_df,
        trend_df=trend_df,
        category_col=selected_category_col,
        numeric_col=selected_numeric_for_category,
        date_col=selected_date_col,
        trend_numeric_col=selected_numeric_for_trend
    )

    st.download_button(
        label="⬇️ Download Business Visual Summary PDF",
        data=visual_summary_pdf,
        file_name="business_visual_summary.pdf",
        mime="application/pdf"
    )

    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- RECOMMENDATIONS ----------------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">✅ Overall Recommendations</div>', unsafe_allow_html=True)

    for rec in cleaned_recommendations:
        st.markdown(
            f'<div class="recommendation-box">{rec}</div>',
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True)

else:
    with st.sidebar:
        st.markdown("## 💬 Ask DataMate")
        st.markdown("Upload one or more CSV/Excel files first.")
        st.caption("DataMate will be available after dataset upload.")

    st.info("Please upload one or more CSV/Excel files to start analysis.")