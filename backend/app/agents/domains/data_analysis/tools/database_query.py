"""Data analysis tools - database query and chart generation.

The database_query tool is created dynamically via create_database_query_tool()
to inject real database connection info at runtime.
"""

from langchain_core.tools import tool
import json


def create_database_query_tool(db_connections: list[dict]):
    """Create a database_query tool with real database connections.

    Args:
        db_connections: List of connection info dicts with keys:
            db_type, host, port, database_name, username, password

    Returns:
        A LangChain tool that executes SQL against the connected databases.
    """
    # Build connection summary for the tool description
    db_summary_parts = []
    for i, conn in enumerate(db_connections):
        db_summary_parts.append(
            f"  {i+1}. {conn['db_type']}://{conn.get('username', '')}@{conn.get('host', 'localhost')}:{conn.get('port', 'default')}/{conn['database_name']}"
        )
    db_summary = "\n".join(db_summary_parts) if db_summary_parts else "  (no databases connected)"

    @tool
    def database_query(sql: str, database_index: int = 0) -> str:
        """Execute a SQL query against the connected database and return results.

        Available databases:
{db_summary}

        Args:
            sql: The SQL query to execute. Must be a valid SELECT statement.
            database_index: 0-based index of the database to query (default: 0, the first one).

        Returns:
            Query results as a JSON string.

        Guidelines:
        - Only use SELECT statements; no INSERT/UPDATE/DELETE
        - Use LIMIT for large result sets (default: 100 rows)
        - Include WHERE clauses for filtering
        - Use proper SQL syntax for the connected database type
        """
        if not db_connections:
            return json.dumps({"error": "No database connected to this agent"}, ensure_ascii=False)

        idx = max(0, min(database_index, len(db_connections) - 1))
        conn = db_connections[idx]

        try:
            rows, columns = _execute_sql(conn, sql)
            # Format results
            max_rows = 100
            truncated = len(rows) > max_rows
            display_rows = rows[:max_rows]

            result_data = [dict(zip(columns, row)) for row in display_rows]

            return json.dumps({
                "database": f"{conn['db_type']}://{conn['database_name']}",
                "query": sql,
                "rows_returned": len(rows),
                "columns": columns,
                "data": result_data,
                "truncated": truncated,
            }, ensure_ascii=False, default=str)
        except Exception as e:
            return json.dumps({
                "error": str(e),
                "database": f"{conn['db_type']}://{conn['database_name']}",
                "query": sql,
            }, ensure_ascii=False)

    # Patch the docstring with actual db summary
    database_query.description = database_query.description.replace("{db_summary}", db_summary)

    return database_query


def _execute_sql(conn: dict, sql: str) -> tuple[list[tuple], list[str]]:
    """Execute SQL and return (rows, columns)."""
    db_type = conn["db_type"]

    if db_type == "mysql":
        import pymysql
        connection = pymysql.connect(
            host=conn.get("host", "localhost"),
            port=conn.get("port", 3306),
            user=conn.get("username", ""),
            password=conn.get("password", ""),
            database=conn["database_name"],
            connect_timeout=10,
            read_timeout=30,
        )
    elif db_type == "postgresql":
        import psycopg2
        connection = psycopg2.connect(
            host=conn.get("host", "localhost"),
            port=conn.get("port", 5432),
            user=conn.get("username", ""),
            password=conn.get("password", ""),
            dbname=conn["database_name"],
            connect_timeout=10,
        )
    elif db_type == "sqlite":
        import sqlite3
        connection = sqlite3.connect(conn["database_name"])
    else:
        raise ValueError(f"Unsupported db_type: {db_type}")

    try:
        cursor = connection.cursor()
        cursor.execute(sql)

        if cursor.description:
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
        else:
            columns = []
            rows = []

        connection.commit()
        return rows, columns
    finally:
        connection.close()


# Keep chart_generator as-is (not dynamic)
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
    return json.dumps({
        "chart_type": chart_type,
        "title": title,
        "x_axis": x_axis,
        "y_axis": y_axis,
        "data_points": len(data) if isinstance(data, list) else "auto-detected",
        "status": "generated",
        "url": f"/charts/{chart_type}_{hash(title) % 10000}.png",
    }, ensure_ascii=False, indent=2)


# Static tools list (without database_query - that must be created dynamically)
STATIC_TOOLS = [chart_generator]


def get_all_tools(enabled_tools: list[str] | None = None, db_connections: list[dict] | None = None) -> list:
    """Get all tools, creating database_query dynamically if needed.

    Args:
        enabled_tools: List of tool IDs to include.
        db_connections: List of database connection dicts for database_query tool.
    """
    db_connections = db_connections or []
    all_tools = []

    # Create dynamic database_query tool
    if db_connections:
        db_query = create_database_query_tool(db_connections)
        all_tools.append(db_query)

    # Add static tools
    all_tools.extend(STATIC_TOOLS)

    # Filter by enabled_tools if specified
    if enabled_tools:
        # "database_query" should match the dynamically created tool
        return [t for t in all_tools if t.name in enabled_tools]

    return all_tools
