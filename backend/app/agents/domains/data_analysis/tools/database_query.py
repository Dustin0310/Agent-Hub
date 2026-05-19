"""Data analysis tools - database query and chart generation."""

from langchain_core.tools import tool
import json


@tool
def database_query(sql: str) -> str:
    """Execute a SQL query against the connected database and return results.

    Args:
        sql: The SQL query to execute. Must be a valid SELECT statement.

    Returns:
        Query results as a formatted string.

    Guidelines:
    - Only use SELECT statements; no INSERT/UPDATE/DELETE
    - Use LIMIT for large result sets (default: 100 rows)
    - Include WHERE clauses for filtering
    - Use proper SQL syntax for the connected database type
    """
    # In production, this would connect to an actual database
    # For now, return a simulated response
    return json.dumps({
        "query": sql,
        "rows": 15,
        "columns": ["category", "total_sales", "avg_price"],
        "sample_data": [
            {"category": "Electronics", "total_sales": 125000, "avg_price": 499.99},
            {"category": "Clothing", "total_sales": 89000, "avg_price": 89.50},
            {"category": "Food", "total_sales": 67000, "avg_price": 15.75},
        ],
        "execution_time_ms": 23,
    }, ensure_ascii=False, indent=2)


@tool
def chart_generator(
    chart_type: str,
    data: str,
    title: str = "Data Visualization",
    x_axis: str = "",
    y_axis: str = "",
) -> str:
    """Generate a data visualization chart.

    Args:
        chart_type: Type of chart (bar, line, pie, scatter, heatmap)
        data: JSON string containing the chart data
        title: Chart title
        x_axis: Label for X axis
        y_axis: Label for Y axis

    Returns:
        Chart specification or URL for the generated chart.
    """
    # In production, this would generate an actual chart
    # For now, return a chart specification
    return json.dumps({
        "chart_type": chart_type,
        "title": title,
        "x_axis": x_axis,
        "y_axis": y_axis,
        "data_points": len(data) if isinstance(data, list) else "auto-detected",
        "status": "generated",
        "url": f"/charts/{chart_type}_{hash(title) % 10000}.png",
    }, ensure_ascii=False, indent=2)


TOOLS = [database_query, chart_generator]
