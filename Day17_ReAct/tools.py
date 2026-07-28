from rag_chats import hybrid_search


def calculate(expression):
    try:
        return str(eval(expression))
    except Exception as e:
        return f"Calculation Error: {e}"


def count_words(text):
    return str(len(text.split()))


def search_vector(query):
    print("Searching:", query)

    retrieved_docs = hybrid_search(query)


    context = []

    for item in retrieved_docs:
        

        context.append(item["document"].page_content)

    return "\n\n".join(context)