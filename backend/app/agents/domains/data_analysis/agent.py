"""Data Analysis Agent - Planner-Executor pattern using LangGraph."""

from typing import Annotated, Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI

from app.agents.domains.data_analysis.prompts import (
    PLANNER_SYSTEM_PROMPT,
    EXECUTOR_SYSTEM_PROMPT,
    REPLAN_SYSTEM_PROMPT,
)
from app.agents.domains.data_analysis.tools import get_all_tools


class DataAnalysisState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    plan: list[str]
    current_step: int
    step_results: list[str]
    is_complete: bool


def create_data_analysis_graph(
    api_key: str,
    base_url: str | None = None,
    model_name: str = "gpt-4o-mini",
    enabled_tools: list[str] | None = None,
    db_connections: list[dict] | None = None,
):
    """Create a Planner-Executor LangGraph for data analysis."""

    tools = get_all_tools(enabled_tools, db_connections=db_connections)
    tool_node = ToolNode(tools)

    llm = ChatOpenAI(
        api_key=api_key,
        base_url=base_url,
        model=model_name,
        temperature=0.1,
        streaming=True,
    )
    llm_with_tools = llm.bind_tools(tools) if tools else llm

    # --- Nodes ---

    def planner(state: DataAnalysisState) -> dict:
        """Analyze the request and create a multi-step plan."""
        messages = state.get("messages", [])
        planner_prompt = SystemMessage(content=PLANNER_SYSTEM_PROMPT)

        # If we have previous results, include them for replanning
        step_results = state.get("step_results", [])
        if step_results:
            results_text = "\n".join(
                f"Step {i+1} result: {r}" for i, r in enumerate(step_results)
            )
            replan_prompt = SystemMessage(
                content=REPLAN_SYSTEM_PROMPT.format(previous_results=results_text)
            )
            response = llm.invoke([replan_prompt] + messages)
        else:
            response = llm.invoke([planner_prompt] + messages)

        # Parse plan from response
        content = response.content
        plan_steps = [
            step.strip().lstrip("0123456789.-) ")
            for step in content.split("\n")
            if step.strip() and not step.strip().startswith("#")
        ]
        plan_steps = [s for s in plan_steps if len(s) > 5][:8]  # Max 8 steps

        # Return plan + the planner's AI message so the stream includes it
        return {
            "plan": plan_steps,
            "current_step": 0,
            "step_results": [],
            "messages": [response],
        }

    def executor(state: DataAnalysisState) -> dict:
        """Execute the current step of the plan."""
        plan = state.get("plan", [])
        current_step = state.get("current_step", 0)
        step_results = state.get("step_results", [])

        if current_step >= len(plan):
            return {"is_complete": True}

        step_description = plan[current_step]
        context = f"Executing step {current_step + 1}/{len(plan)}: {step_description}\n"

        if step_results:
            context += f"Previous results: {'; '.join(step_results)}\n"

        executor_prompt = SystemMessage(
            content=EXECUTOR_SYSTEM_PROMPT.format(
                step=step_description,
                step_number=current_step + 1,
                total_steps=len(plan),
                context=context,
            )
        )

        messages = state.get("messages", [])
        # Use last human message for context
        human_msgs = [m for m in messages if isinstance(m, HumanMessage)]
        last_human = human_msgs[-1] if human_msgs else HumanMessage(content="Continue")

        if tools:
            response = llm_with_tools.invoke([executor_prompt, last_human])
        else:
            response = llm.invoke([executor_prompt, last_human])

        # Record result
        new_results = list(step_results)
        new_results.append(response.content)
        new_step = current_step + 1

        return {
            "messages": [response],
            "current_step": new_step,
            "step_results": new_results,
        }

    def summarizer(state: DataAnalysisState) -> dict:
        """Summarize all step results into a final answer."""
        step_results = state.get("step_results", [])
        plan = state.get("plan", [])

        summary_prompt = SystemMessage(
            content=(
                "You are a data analysis summarizer. Based on the analysis steps and their results, "
                "provide a clear, comprehensive final answer to the user's original question.\n\n"
                f"Plan executed:\n{chr(10).join(f'- {s}' for s in plan)}\n\n"
                f"Results:\n{chr(10).join(f'- {r}' for r in step_results)}\n\n"
                "Provide a well-structured summary with key findings and actionable insights."
            )
        )

        messages = state.get("messages", [])
        human_msgs = [m for m in messages if isinstance(m, HumanMessage)]
        last_human = human_msgs[-1] if human_msgs else HumanMessage(content="Summarize")

        response = llm.invoke([summary_prompt, last_human])
        return {"messages": [response], "is_complete": True}

    # --- Routing ---

    def should_continue(state: DataAnalysisState) -> Literal["execute", "replan", "summarize"]:
        plan = state.get("plan", [])
        current_step = state.get("current_step", 0)
        step_results = state.get("step_results", [])

        # If no plan yet or all steps done
        if current_step >= len(plan) and step_results:
            return "summarize"

        # Replan every 3 steps to adjust based on results
        if current_step > 0 and current_step % 3 == 0 and step_results:
            return "replan"

        return "execute"

    def should_use_tools(state: DataAnalysisState) -> Literal["tools", "continue"]:
        messages = state.get("messages", [])
        if messages:
            last = messages[-1]
            if isinstance(last, AIMessage) and last.tool_calls:
                return "tools"
        return "continue"

    # --- Build Graph ---

    graph = StateGraph(DataAnalysisState)

    graph.add_node("planner", planner)
    graph.add_node("executor", executor)
    graph.add_node("replan", planner)
    graph.add_node("summarizer", summarizer)
    if tools:
        graph.add_node("tools", tool_node)

    # Start -> Planner
    graph.add_edge(START, "planner")

    # Planner -> Executor (always execute after planning)
    graph.add_conditional_edges("planner", should_continue)

    # Executor -> tools or continue
    if tools:
        graph.add_conditional_edges("executor", should_use_tools, {
            "tools": "tools",
            "continue": "continue_node",
        })
        graph.add_node("continue_node", lambda state: state)
        graph.add_conditional_edges("continue_node", should_continue)
        graph.add_edge("tools", "continue_node")
    else:
        graph.add_conditional_edges("executor", should_continue)

    # Replan -> execute loop
    graph.add_conditional_edges("replan", should_continue)

    # Summarizer -> END
    graph.add_edge("summarizer", END)

    return graph.compile()
