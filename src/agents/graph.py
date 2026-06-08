from langgraph.graph import StateGraph, START, END

from src.agents.state import DiagnosticState
from src.agents.nodes import network_agent_node, hardware_agent_node


def router(state: DiagnosticState):
    """
    Synchronous conditional routing function.
    Reads the last message and decides the next step.
    """

    last_message = state["message"][-1]

    if last_message.tool_calls:
        return "tools."
    
    if state["sender"] == "Network Agent":
        if "hardware" in last_message.content.lower():
            return "Hardware_Agent"
        return END
    
    if state["sender"] == "Hardware Agent":
        return END


workflow = StateGraph(DiagnosticState)

workflow.add_node("Network_Agent", network_agent_node)
workflow.add_node("Hardware_Agent", hardware_agent_node)

workflow.add_edge(START, "Network_Agent")
workflow.add_conditional_edges(
    "Network_Agent",
    router,
    {
        "Hardware_Agent": "Hardware_Agent",
        "tools": "tools",
        END: END
    }
)

app = workflow.compile()
