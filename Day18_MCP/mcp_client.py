from mcp import StdioServerParameters


filesystem_server_params = StdioServerParameters(
    command="npx",
    args=[
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "C:\\internship\\week 3\\week 4"
    ]
)


rag_server_params = StdioServerParameters(
    command="python",
    args=[
        "rag_server.py"
    ]
)