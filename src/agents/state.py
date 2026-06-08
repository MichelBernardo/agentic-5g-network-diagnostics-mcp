from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage
from langgraph.graph.messages import add_messages


class DiagnosticState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

    sender: str

    final_report: str | None