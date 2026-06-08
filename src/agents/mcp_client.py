import asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client
from langchain_core.tools import StructuredTool
from pydantic import create_model


class LangChainMCPClient:
    def __init__(self, server_url: str = "http://localhost:8000/see"):
        self.server_url = server_url
        self.tools = []
    
    async def load_tools(self):
        async with sse_client(self.server_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()

                mcp_tools_response = await session.list_tools()

                for mcp_tool in mcp_tools_response.tools:
                    properties = mcp_tool.inputSchema.get("properties", {})
                    fields = {
                        name: (str if prop.get("type") == "string" else int, ...)
                        for name, prop in properties.items()
                    }
                    SchemaModel = create_model(f"{mcp_tool.name}Schema", **fields)

                    async def run_tool_async(tool_name=mcp_tool.name, **kwargs):
                        async with sse_client(self.server_url) as (r, w):
                            async with ClientSession(r, w) as exec_session:
                                await exec_session.initialize()
                                result = await exec_session.call_tool(tool_name, arguments=kwargs)
                                return result.content[0].text
                            
                    langchain_tool = StructuredTool.from_function(
                        func=None,
                        coroutine=run_tool_async,
                        name=mcp_tool.name,
                        description=mcp_tool.description,
                        args_schema=SchemaModel
                    )
                    self.tools.append(langchain_tool)

        return self.tools