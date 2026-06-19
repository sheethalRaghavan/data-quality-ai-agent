import ollama


def generate_ollama_summary(quality_result: dict, insights: list, recommendations: list) -> str:
    """
    Generate a human-like AI summary using local Ollama model.
    """

    prompt = f"""
You are a data analyst assistant.

Create a short business-friendly executive summary for the uploaded dataset.

Data Quality Result:
- Total Rows: {quality_result["total_rows"]}
- Total Columns: {quality_result["total_columns"]}
- Data Quality Score: {quality_result["quality_score"]}/100
- Missing Values: {quality_result["missing_summary"]}
- Duplicate Rows: {quality_result["duplicate_rows"]}

Basic Insights:
{insights}

Recommendations:
{recommendations}

Write the summary in simple professional language.
Keep it under 120 words.
Mention the main data quality issues and next action.
"""

    try:
        response = ollama.chat(
            model="llama3.2:1b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]

    except Exception as e:
        return f"AI summary could not be generated. Error: {str(e)}"


def generate_chat_response(
    user_question: str,
    quality_result: dict,
    insights: list,
    recommendations: list,
    dataset_preview: str
) -> str:
    """
    Generate chatbot response using local Ollama model based on uploaded dataset analysis.
    """

    prompt = f"""
You are a helpful data analyst chatbot.

The user uploaded a dataset and wants to ask questions about it.

Use the available dataset analysis below to answer the user's question.

Dataset Quality Result:
- Total Rows: {quality_result["total_rows"]}
- Total Columns: {quality_result["total_columns"]}
- Data Quality Score: {quality_result["quality_score"]}/100
- Missing Values: {quality_result["missing_summary"]}
- Duplicate Rows: {quality_result["duplicate_rows"]}
- Data Types: {quality_result["data_types"]}

Basic Insights:
{insights}

Recommendations:
{recommendations}

Dataset Preview:
{dataset_preview}

User Question:
{user_question}

Instructions:
- Answer in simple professional language.
- Be specific to the uploaded dataset.
- If the answer is not available from the given data, say that clearly.
- Keep the answer short and useful.
"""

    try:
        response = ollama.chat(
            model="llama3.2:1b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]

    except Exception as e:
        return f"Chat response could not be generated. Error: {str(e)}"