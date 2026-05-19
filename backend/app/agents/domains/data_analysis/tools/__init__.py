from app.agents.domains.data_analysis.tools.database_query import TOOLS as db_tools
from langchain_core.tools import tool


def get_all_tools(enabled_tools: list[str] | None = None) -> list:
    """Get all data analysis tools, optionally filtered by enabled_tools IDs."""
    all_tools = list(db_tools)
    if enabled_tools is None:
        return all_tools
    return [t for t in all_tools if t.name in enabled_tools]
