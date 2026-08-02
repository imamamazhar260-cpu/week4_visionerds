from config import client, MODEL
from prompt import ROUTER_PROMPT


def route_question(question):

    q = question.lower().strip()

    # ---------- TOOL ----------
    tool_keywords = [
        "calculate",
        "count words",
        "word count"
    ]

    math_symbols = ["+", "-", "*", "/", "%", "**"]

    if any(keyword in q for keyword in tool_keywords):
        return "tool"

    if any(symbol in q for symbol in math_symbols):
        return "tool"

    # ---------- RAG ----------
    rag_keywords = [
        "view",
        "views",
        "virtual view",
        "virtual views",
        "materialized view",
        "materialized views",
        "indexed view",
        "indexed views",
        "index",
        "indexes",
        "trigger",
        "triggers",
        "constraint",
        "constraints",
        "normalization",
        "key",
        "keys",
        "database",
        "sql",
        "pdf",
        "notes",
        "document"
    ]

    if any(keyword in q for keyword in rag_keywords):
        return "rag"

    # ---------- LLM ----------
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": ROUTER_PROMPT
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return response.choices[0].message.content.strip().lower()