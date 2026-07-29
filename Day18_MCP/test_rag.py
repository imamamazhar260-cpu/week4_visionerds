import asyncio

from mcp import ClientSession
from mcp.client.stdio import stdio_client

from mcp_client import rag_server_params


async def main():

    async with stdio_client(rag_server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("Connected")

            tools = await session.list_tools()

            print(tools)


asyncio.run(main())