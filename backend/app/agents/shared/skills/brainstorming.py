"""Shared skills and tools available across all agent domains."""

from langchain_core.tools import tool


# --- Shared Skills ---

@tool
def brainstorming(topic: str, perspective: str = "creative") -> str:
    """Generate creative ideas and perspectives on a given topic.

    Use this when you need to:
    - Explore a topic from multiple angles
    - Generate creative solutions
    - Think outside the box
    - Produce a list of ideas

    Args:
        topic: The topic or problem to brainstorm about
        perspective: The thinking perspective (creative, analytical, practical, critical)
    """
    perspectives = {
        "creative": "imaginative and unconventional",
        "analytical": "logical and data-driven",
        "practical": "realistic and actionable",
        "critical": "challenging assumptions and finding risks",
    }
    p_desc = perspectives.get(perspective, "balanced")
    return (
        f"Brainstorming on '{topic}' ({p_desc} perspective):\n\n"
        f"1. Explore the core challenge: What is the fundamental problem?\n"
        f"2. Consider analogous situations: How have others solved similar problems?\n"
        f"3. Challenge assumptions: What if the constraints were different?\n"
        f"4. Combine ideas: How can existing concepts be merged?\n"
        f"5. Reverse thinking: What would make this worse? (Then invert)\n"
    )


SHARED_SKILLS = [brainstorming]


# --- Shared Tools ---

@tool
def web_search(query: str, num_results: int = 5) -> str:
    """Search the internet for information on a given query.

    Use this when you need to:
    - Find current information or news
    - Look up facts or data
    - Research a topic
    - Verify information

    Args:
        query: The search query
        num_results: Number of results to return (1-10)
    """
    # In production, this would call a real search API
    return (
        f"Web search results for '{query}':\n\n"
        f"[1] Relevant article about {query} - example.com/article1\n"
        f"[2] Research paper on {query} - research.org/paper\n"
        f"[3] Tutorial: Understanding {query} - docs.example.com\n"
        f"\n(Note: Web search is simulated in development mode)"
    )


SHARED_TOOLS = [web_search]
