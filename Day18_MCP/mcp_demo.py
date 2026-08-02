import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


server_params = StdioServerParameters(
    command="npx",
    args=[
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "C:\\internship\\week 3\\week 4"
    ]
)


async def main():

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("Connected to MCP Server!")

            # -----------------------------
            # List Available Tools
            # -----------------------------
            tools = await session.list_tools()

            print("\n========== AVAILABLE MCP TOOLS ==========\n")

            for tool in tools.tools:
                print(f"Tool Name : {tool.name}")
                print(f"Description : {tool.description}")
                print("-" * 50)

            # -----------------------------
            # List Directory
            # -----------------------------
            print("\n========== LIST DIRECTORY ==========\n")

            result = await session.call_tool(
                "list_directory",
                {
                    "path": "."
                }
            )

            print(result.content[0].text)

            # -----------------------------
            # Read File
            # -----------------------------
            print("\n========== READ FILE ==========\n")

            result = await session.call_tool(
                "read_text_file",
                {
                    "path": "Day18_MCP/main.py"
                }
            )

            print(result.content[0].text)

            # -----------------------------
            # Search Python Files
            # -----------------------------
            print("\n========== SEARCH FILES ==========\n")

            result = await session.call_tool(
    "search_files",
    {
        "path": ".",
        "pattern": "**/*.py"
    }
)

            print(result.content[0].text)

            # -----------------------------
            # Get File Information
            # -----------------------------
            print("\n========== FILE INFO ==========\n")

            result = await session.call_tool(
                "get_file_info",
                {
                    "path": "Day18_MCP/main.py"
                }
            )

            print(result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())