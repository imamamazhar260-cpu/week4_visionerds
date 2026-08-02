async def get_openai_tools(session):

    mcp_tools = await session.list_tools()

    tools = []

    for tool in mcp_tools.tools:

        tools.append(
            {
                "type": "function",
                "function": {
                    "name": tool.name,

                    "description": tool.description 
                    if tool.description 
                    else f"Tool for {tool.name}",

                    "parameters": tool.inputSchema
                }
            }
        )

    return tools