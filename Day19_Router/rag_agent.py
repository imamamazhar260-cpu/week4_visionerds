from rag_chat import hybrid_search


def retrieve(question):

    results = hybrid_search(question)

    if not results:
        return "No relevant information found."

    context = ""

    for item in results:

        context += item["document"].page_content
        context += "\n\n"

    return context