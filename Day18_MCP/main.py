import json
import asyncio

from mcp import ClientSession
from mcp.client.stdio import stdio_client

from config import client
from prompt import SYSTEM_PROMPT
from mcp_client import (
    filesystem_server_params,
    rag_server_params
)
from mcp_tools import get_openai_tools


async def main():

    async with stdio_client(filesystem_server_params) as (fs_read, fs_write):

        async with ClientSession(fs_read, fs_write) as fs_session:

            await fs_session.initialize()


            async with stdio_client(rag_server_params) as (rag_read, rag_write):

                async with ClientSession(rag_read, rag_write) as rag_session:

                    await rag_session.initialize()

                    print("Connected to both MCP Servers!")


                    fs_tools = await get_openai_tools(fs_session)

                    rag_tools = await get_openai_tools(rag_session)


                    tools = fs_tools + rag_tools


                    messages = [
                        {
                            "role": "system",
                            "content": SYSTEM_PROMPT
                        }
                    ]


                    while True:

                        question = input("\nYou: ")

                        if question.lower() == "exit":
                            print("Goodbye!")
                            break


                        messages.append(
                            {
                                "role": "user",
                                "content": question
                            }
                        )


                        print("\n========== REACT LOOP ==========")


                        response = client.chat.completions.create(
                            model="openai/gpt-oss-120b",
                            messages=messages,
                            tools=tools,
                            tool_choice="auto"
                        )


                        response_message = response.choices[0].message


                        while response_message.tool_calls:

                            tool_call = response_message.tool_calls[0]

                            tool_name = tool_call.function.name

                            tool_args = json.loads(
                                tool_call.function.arguments
                            )


                            print("\nCalling:", tool_name)


                            if tool_name == "search_vector_tool":

                                result = await rag_session.call_tool(
                                    tool_name,
                                    tool_args
                                )

                            else:

                                result = await fs_session.call_tool(
                                    tool_name,
                                    tool_args
                                )


                            print("\nObserve:")
                            print(result.content[0].text)


                            messages.append(
                                {
                                    "role": "assistant",
                                    "content": None,
                                    "tool_calls": [
                                        {
                                            "id": tool_call.id,
                                            "type": "function",
                                            "function": {
                                                "name": tool_name,
                                                "arguments": tool_call.function.arguments
                                            }
                                        }
                                    ]
                                }
                            )


                            messages.append(
                                {
                                    "role": "tool",
                                    "tool_call_id": tool_call.id,
                                    "content": result.content[0].text
                                }
                            )


                            response = client.chat.completions.create(
                                model="openai/gpt-oss-120b",
                                messages=messages,
                                tools=tools,
                                tool_choice="auto"
                            )


                            response_message = response.choices[0].message


                        print("\n========== FINAL ANSWER ==========")
                        print(response_message.content)


                        messages.append(
                            {
                                "role": "assistant",
                                "content": response_message.content
                            }
                        )
if __name__ == "__main__":
    asyncio.run(main())