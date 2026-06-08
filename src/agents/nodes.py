from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.state import DiagnosticState
from src.core.config import settings
from src.agents.mcp_client import LangChainMCPClient


llm = ChatNVIDIA(
    model="meta/llama3-70b-instruct",
    nvidia_api_key=settings.NVIDIA_API_KEY
)

mcp_tools = []
llm_with_tools = llm.bind_tools(mcp_tools)


async def setup_llm_with_tools():
    llm = ChatNVIDIA(
        model="meta/llama3-70b-instruct",
        nvidia_api_key=settings.NVIDIA_API_KEY
    )

    mcp_client = LangChainMCPClient(server_url="http://localhost:8000/see")
    tools = await mcp_client.load_tools()

    return llm.bind_tools(tools), tools


async def network_agent_node(state: DiagnosticState):
    """ Network Specialist Agent """

    sys_msg = SystemMessage(
        content="""
            You are an Open RAN and 5G Networks specialist.
            Your job is diagnose network problems using telemetry tools.
            If the problem is physical or hardware-related, pass the task on to the hardware specialist.
        """
    )

    messages = [sys_msg] + state["messages"]

    response = await llm_with_tools.ainvoke(messages)

    return {
        "messages": [response],
        "sender": "Network Agent"
    }


async def hardware_agent_node(state: DiagnosticState):
    """ Physical and Manual Infrastructure Specialist Agent """

    sys_msg = SystemMessage(
        content="""
            You are Hardware Specialist.
            Consult for the policies and technical manuals to confirm the physical limitations of the equipment.
            Generate a final diagnosis if you have the answers.
        """
    )

    messages = [sys_msg] + state["messages"]

    response = await llm_with_tools.ainvoke(messages)

    return {
        "messages": [response],
        "sender": "Hardware Agent"
    }