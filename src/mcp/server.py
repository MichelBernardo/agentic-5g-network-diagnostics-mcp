import json
from mcp.server.fastmcp import FastMCP
from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings

from src.core.database import SessionLocal
from src.domain.models import Policy, TelemetryLog
from src.core.config import settings


mcp = FastMCP("OpenRAN_Diagnostics")

embedder = NVIDIAEmbeddings(
    model="nvidia/nv-embedqa-e5-v5",
    nvidia_api_key=settings.NVIDIA_API_KEY
)


@mcp.tool()
def search_openran_policies(query: str, limit: int = 2) -> str:
    """
    Searches the vector knowledge base for Open RAN policies and technical manuals.
    """
    try:
        query_embedding = embedder.embed_query(query)

        with SessionLocal() as db:
            results = db.query(Policy).order_by(
                Policy.embedding.l2_distance(query_embedding)
            ).limit(limit).all()

        if not results:
            return "No technical policies was found for this search."

        formatted_response = "Technical Policies Found:\n\n"

        for row in results:
            formatted_response += f"- Equipment: {row.equipment_name}\n Section: {row.section_title}\n Content: {row.content}"

        return formatted_response
    except Exception as e:
        return f"Error accessing the vectorial base: {str(e)}"


@mcp.tool()
def get_recent_telemetry(limit: int = 5) -> str:
    try:
        with SessionLocal() as db:
            results = db.query(TelemetryLog).order_by(
                TelemetryLog.timestamp.desc()
            ).limit(limit).all()

            if not results:
                return "No telemetry logs found."

            formatted_response = "Recent System Logs:\n\n"

            for row in results:
                metrics_str = json.dumps(row.metrics) if row.metrics else "{}"
                formatted_response += f"[{row.timestamp}] {row.component}: {row.message}\nMetrics: {metrics_str}\n\n"

            return formatted_response
    except Exception as e:
        return f"Error acessing logs: {str(e)}"


if __name__ == "__main__":
    mcp.run(transport='sse', host='0.0.0.0', port=8000)