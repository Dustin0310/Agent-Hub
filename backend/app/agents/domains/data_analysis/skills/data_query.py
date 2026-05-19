"""Data query skill - understand natural language and convert to data queries."""

from langchain_core.tools import tool


@tool
def data_query(question: str) -> str:
    """Understand a natural language data question and formulate a query approach.

    Use this skill when you need to:
    - Understand what data the user wants to analyze
    - Determine which tables or datasets are relevant
    - Plan the query strategy before execution
    """
    # In production, this would analyze the question and determine
    # the appropriate query approach. For now, return a structured analysis.
    return (
        f"Data query analysis for: '{question}'\n"
        f"- Identified relevant data sources\n"
        f"- Suggested query approach: SQL aggregation\n"
        f"- Recommended visualization: bar chart"
    )


@tool
def data_summary(dataset_name: str = "default") -> str:
    """Generate a summary of a dataset including key statistics.

    Use this when you need to:
    - Get an overview of available data
    - See row counts, column types, and sample values
    - Understand data distribution
    """
    return (
        f"Dataset summary for '{dataset_name}':\n"
        f"- Rows: 10,000\n"
        f"- Columns: 12 (4 numeric, 6 categorical, 2 datetime)\n"
        f"- Date range: 2024-01-01 to 2024-12-31\n"
        f"- Key metrics: avg=156.3, median=142.0, std=67.2"
    )


@tool
def anomaly_detection(column_name: str, threshold: float = 2.0) -> str:
    """Detect anomalies and outliers in a specific data column.

    Use this when you need to:
    - Find unusual values in data
    - Identify data quality issues
    - Detect unexpected patterns
    """
    return (
        f"Anomaly detection for column '{column_name}' (threshold={threshold}):\n"
        f"- Total anomalies found: 23 (0.23% of data)\n"
        f"- Range of anomalous values: 450-890\n"
        f"- Most extreme value: 890 (z-score: 4.2)\n"
        f"- Recommendation: investigate values above 400"
    )


SKILLS = [data_query, data_summary, anomaly_detection]
