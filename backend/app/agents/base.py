"""Agent factory - builds LangGraph StateGraph based on execution pattern."""

from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from typing import Optional


def build_agent_graph(
    execution_pattern: str,
    provider: str,
    api_key: str,
    base_url: Optional[str],
    model_name: str,
    system_prompt: str,
    enabled_tools: list[str],
    enabled_skills: list[str],
    domain: str = "",
    db_connections: Optional[list[dict]] = None,
):
    """Build a LangGraph StateGraph based on execution pattern and domain.

    If a domain-specific agent builder exists, use it.
    Otherwise, fall back to generic pattern builders.
    """
    # Try domain-specific agent first
    if domain == "data_analysis":
        try:
            from app.agents.domains.data_analysis.agent import create_data_analysis_graph
            return create_data_analysis_graph(
                api_key=api_key,
                base_url=base_url,
                model_name=model_name,
                enabled_tools=enabled_tools or None,
                db_connections=db_connections,
            )
        except Exception:
            pass  # Fall back to generic

    # Build LLM
    llm = ChatOpenAI(
        api_key=api_key,
        base_url=base_url,
        model=model_name,
        streaming=True,
    )

    # Collect all available tools
    all_tools = _collect_tools(enabled_tools, db_connections=db_connections)

    if execution_pattern == "planner_executor":
        return _build_planner_executor(llm, system_prompt, all_tools)
    elif execution_pattern == "multi_agent":
        return _build_react(llm, system_prompt, all_tools)  # fallback for MVP
    else:
        return _build_react(llm, system_prompt, all_tools)


def _collect_tools(enabled_tools: list[str], db_connections: Optional[list[dict]] = None) -> list:
    """Collect tools from all domains and shared modules."""
    tool_map = {}

    # Shared tools
    try:
        from app.agents.shared.skills.brainstorming import SHARED_TOOLS
        for t in SHARED_TOOLS:
            tool_map[t.name] = t
    except ImportError:
        pass

    # Data analysis tools - use dynamic tool factory with db_connections
    db_connections = db_connections or []
    try:
        from app.agents.domains.data_analysis.tools.database_query import create_database_query_tool, STATIC_TOOLS
        if db_connections:
            db_query_tool = create_database_query_tool(db_connections)
            tool_map[db_query_tool.name] = db_query_tool
        for t in STATIC_TOOLS:
            tool_map[t.name] = t
    except ImportError:
        pass

    # Data analysis skills (also exposed as tools for LLM)
    try:
        from app.agents.domains.data_analysis.skills.data_query import SKILLS as da_skills
        for t in da_skills:
            tool_map[t.name] = t
    except ImportError:
        pass

    return [tool_map[tid] for tid in enabled_tools if tid in tool_map]


def _build_react(llm, system_prompt: str, tools: list):
    """Build ReAct pattern: agent -> condition -> tool -> loop."""

    llm_with_tools = llm.bind_tools(tools) if tools else llm

    def agent_node(state: MessagesState):
        messages = state["messages"]
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=system_prompt)] + messages
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    def tool_node(state: MessagesState):
        from langchain_core.messages import ToolMessage
        last_msg = state["messages"][-1]
        tool_calls = getattr(last_msg, "tool_calls", [])
        results = []
        tool_map = {t.name: t for t in tools}
        for tc in tool_calls:
            if tc["name"] in tool_map:
                result = tool_map[tc["name"]].invoke(tc["args"])
                results.append(
                    ToolMessage(content=str(result), tool_call_id=tc["id"])
                )
        return {"messages": results}

    def should_use_tool(state: MessagesState):
        last_msg = state["messages"][-1]
        if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
            return "tools"
        return END

    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)

    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", should_use_tool, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()


def _build_planner_executor(llm, system_prompt: str, tools: list):
    """Build Planner-Executor pattern: plan -> execute -> replan loop."""

    planner_prompt = system_prompt + "\n\nYou are in planner mode. Break down the user's request into clear, actionable steps. Output a numbered plan."

    executor_prompt = system_prompt + "\n\nYou are in executor mode. Execute the current step of the plan using available tools. Report the result concisely."

    replanner_prompt = system_prompt + "\n\nYou are in replan mode. Based on the execution results, decide: continue with the next step, adjust the plan, or conclude with a final answer."

    llm_with_tools = llm.bind_tools(tools) if tools else llm

    def planner_node(state: MessagesState):
        messages = state["messages"]
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=planner_prompt)] + messages
        response = llm.invoke(messages)
        return {"messages": [response]}

    def executor_node(state: MessagesState):
        messages = state["messages"]
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=executor_prompt)] + messages
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    def tool_node(state: MessagesState):
        from langchain_core.messages import ToolMessage
        last_msg = state["messages"][-1]
        tool_calls = getattr(last_msg, "tool_calls", [])
        results = []
        tool_map = {t.name: t for t in tools}
        for tc in tool_calls:
            if tc["name"] in tool_map:
                result = tool_map[tc["name"]].invoke(tc["args"])
                results.append(
                    ToolMessage(content=str(result), tool_call_id=tc["id"])
                )
        return {"messages": results}

    def replanner_node(state: MessagesState):
        messages = state["messages"]
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=replanner_prompt)] + messages
        response = llm.invoke(messages)
        return {"messages": [response]}

    def should_use_tool(state: MessagesState):
        last_msg = state["messages"][-1]
        if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
            return "tools"
        return "replan"

    def should_continue(state: MessagesState):
        last_msg = state["messages"][-1]
        content = last_msg.content.lower() if last_msg.content else ""
        if "final answer" in content or "conclude" in content or "done" in content:
            return END
        return "execute"

    graph = StateGraph(MessagesState)
    graph.add_node("plan", planner_node)
    graph.add_node("execute", executor_node)
    graph.add_node("tools", tool_node)
    graph.add_node("replan", replanner_node)

    graph.add_edge(START, "plan")
    graph.add_conditional_edges("plan", should_continue, {"execute": "execute", END: END})
    graph.add_conditional_edges("execute", should_use_tool, {"tools": "tools", "replan": "replan"})
    graph.add_edge("tools", "replan")
    graph.add_conditional_edges("replan", should_continue, {"execute": "execute", END: END})

    return graph.compile()
