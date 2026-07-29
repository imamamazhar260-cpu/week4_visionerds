import sys

from fastmcp import FastMCP

from rag_chats import hybrid_search


mcp = FastMCP("RAG MCP Server")


@mcp.tool()
def search_vector_tool(query: str):

    results = hybrid_search(query)

    context = ""

    for item in results:

        doc = item["document"]

        context += (
            doc.page_content
            + "\n\n"
        )

    return context



if __name__ == "__main__":

    print(
        "RAG MCP Server Running",
        file=sys.stderr
    )

    mcp.run()