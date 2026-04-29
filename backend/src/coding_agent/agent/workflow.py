"""LangGraph workflow for the coding agent."""

from typing import Literal

from langgraph.graph import StateGraph, END

from .state import AgentState, create_initial_state
from .edges import route_after_think, route_after_delegate, should_continue_loop


async def think_node(state: AgentState) -> AgentState:
    """Commander thinks about the task and creates a plan."""
    from .commander import CommanderAgent
    from coding_agent.llm import DeepSeekProvider

    # Create a commander agent instance
    llm = DeepSeekProvider()
    commander = CommanderAgent("commander", llm, {})

    # Execute thinking
    result = await commander.think({
        "task": state.task,
        "history": state.messages,
    })

    state.plan = result
    state.needs_confirmation = result.get("needs_confirmation", False)

    return state


async def act_node(state: AgentState) -> AgentState:
    """Commander acts on the plan by delegating."""
    from .commander import CommanderAgent

    if not state.plan:
        state.error = "No plan available"
        return state

    # Execute the plan
    results = await CommanderAgent.act(None, state.plan)

    # Update agent results
    for result in results:
        agent_type = result.get("agent", "unknown")
        state.agent_results[agent_type] = result

    return state


async def coder_node(state: AgentState) -> AgentState:
    """Coder agent handles code tasks."""
    from .coder import CoderAgent

    if state.task:
        coder = CoderAgent("coder", None, {})
        result = await coder.execute(state.task)
        state.agent_results["coder"] = result

    return state


async def reviewer_node(state: AgentState) -> AgentState:
    """Reviewer agent handles review tasks."""
    from .reviewer import ReviewerAgent

    if state.task:
        reviewer = ReviewerAgent("reviewer", None, {})
        result = await reviewer.execute(state.task)
        state.agent_results["reviewer"] = result

    return state


async def terminal_node(state: AgentState) -> AgentState:
    """Terminal agent handles shell tasks."""
    from .terminal import TerminalAgent

    if state.task:
        terminal = TerminalAgent("terminal", None, {})
        result = await terminal.execute(state.task)
        state.agent_results["terminal"] = result

    return state


async def aggregate_node(state: AgentState) -> AgentState:
    """Aggregate results from sub-agents."""
    from .commander import CommanderAgent

    aggregated = await CommanderAgent.aggregate_results(None, state.agent_results)
    state.result = aggregated
    state.is_complete = True

    return state


def create_agent_workflow():
    """Create the main agent workflow graph."""

    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("think", think_node)
    workflow.add_node("act", act_node)
    workflow.add_node("coder", coder_node)
    workflow.add_node("reviewer", reviewer_node)
    workflow.add_node("terminal", terminal_node)
    workflow.add_node("aggregate", aggregate_node)

    # Set entry point
    workflow.set_entry_point("think")

    # Add edges
    workflow.add_conditional_edges(
        "think",
        route_after_think,
        {
            "delegate": "act",
            "confirm": END,
            "complete": END,
        }
    )

    workflow.add_edge("act", "coder")

    workflow.add_conditional_edges(
        "coder",
        lambda state: "reviewer" if state.plan.get("agents", []) else "aggregate",
        {
            "reviewer": "reviewer",
            "aggregate": "aggregate",
        }
    )

    workflow.add_edge("reviewer", "aggregate")
    workflow.add_edge("terminal", "aggregate")
    workflow.add_edge("aggregate", END)

    return workflow.compile()


# Singleton workflow instance
_agent_workflow = None


def get_agent_workflow():
    """Get the singleton workflow instance."""
    global _agent_workflow
    if _agent_workflow is None:
        _agent_workflow = create_agent_workflow()
    return _agent_workflow


async def run_agent_task(task: dict[str, Any]) -> dict[str, Any]:
    """Run an agent task through the workflow."""
    workflow = get_agent_workflow()
    initial_state = create_initial_state(task)

    result = await workflow.ainvoke(initial_state)
    return result